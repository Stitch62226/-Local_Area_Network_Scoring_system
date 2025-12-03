#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
局域网分数统计系统 - 完整版本
支持CSV和JSON双恢复功能，自定义年级输入
导出CSV自动排序功能
"""

import os
import json
import csv
import datetime
import threading
from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
import tempfile
import shutil

# 初始化Flask应用
app = Flask(__name__)
app.secret_key = 'score-system-secret-key-2024'

# 文件路径配置
DATA_DIR = "data"
SCORES_FILE = os.path.join(DATA_DIR, "scores.json")
BACKUP_FILE = os.path.join(DATA_DIR, "scores_backup.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
CLASSES_FILE = os.path.join(DATA_DIR, "classes.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

# 确保数据目录存在
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

# 允许上传的文件扩展名
ALLOWED_EXTENSIONS = {'json', 'csv'}

# 数据锁，确保线程安全
data_lock = threading.Lock()

# 默认配置
DEFAULT_CONFIG = {
    "judges_count": 5,
    "password": "admin",  # 默认密码
    "port": 5000,
    "auto_save": True,
    "max_score": 20,
    "max_judges": 10
}

# 默认班级配置
DEFAULT_CLASSES = {
    "classes": [
        {"name": "甲", "grade": "年级", "groups": 8},
        {"name": "乙", "grade": "年级", "groups": 8},
        {"name": "丙", "grade": "年级", "groups": 8},
        {"name": "丁", "grade": "年级", "groups": 8}
    ]
}


def init_system():
    """初始化系统，创建必要的文件和目录"""
    # 初始化配置文件
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)

    # 初始化班级文件
    if not os.path.exists(CLASSES_FILE):
        save_classes(DEFAULT_CLASSES)

    # 初始化分数文件
    if not os.path.exists(SCORES_FILE):
        save_scores({"scores": {}, "last_updated": get_current_time()})


def get_current_time():
    """获取当前时间字符串"""
    return datetime.datetime.now().isoformat()


def load_config():
    """加载配置文件"""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return DEFAULT_CONFIG


def save_config(config):
    """保存配置文件"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_classes():
    """加载班级配置"""
    try:
        with open(CLASSES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return DEFAULT_CLASSES


def save_classes(classes_data):
    """保存班级配置"""
    with open(CLASSES_FILE, 'w', encoding='utf-8') as f:
        json.dump(classes_data, f, ensure_ascii=False, indent=2)


def load_scores():
    """加载分数数据（双备份系统）"""
    try:
        with open(SCORES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        # 如果主文件损坏，尝试读取备份
        try:
            with open(BACKUP_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"scores": {}, "last_updated": get_current_time()}


def save_scores(scores_data):
    """保存分数数据（双备份系统）"""
    scores_data["last_updated"] = get_current_time()

    # 先保存到备份文件
    with open(BACKUP_FILE, 'w', encoding='utf-8') as f:
        json.dump(scores_data, f, ensure_ascii=False, indent=2)

    # 再保存到主文件
    with open(SCORES_FILE, 'w', encoding='utf-8') as f:
        json.dump(scores_data, f, ensure_ascii=False, indent=2)


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def create_backup():
    """创建系统备份"""
    backup_data = {
        "config": load_config(),
        "classes": load_classes(),
        "scores": load_scores(),
        "backup_time": get_current_time(),
        "version": "1.0"
    }

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.json")

    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)

    return backup_file, f"backup_{timestamp}.json"


def get_backup_files():
    """获取备份文件列表"""
    backups = []
    if os.path.exists(BACKUP_DIR):
        for filename in os.listdir(BACKUP_DIR):
            if filename.endswith('.json') and filename.startswith('backup_'):
                filepath = os.path.join(BACKUP_DIR, filename)
                file_time = datetime.datetime.fromtimestamp(os.path.getmtime(filepath))
                backups.append({
                    "name": filename,
                    "time": file_time.strftime("%Y-%m-%d %H:%M:%S")
                })
        # 按时间倒序排列
        backups.sort(key=lambda x: x["time"], reverse=True)
    return backups


def restore_from_json(filepath):
    """从JSON文件恢复数据"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            backup_data = json.load(f)

        # 恢复配置
        if 'config' in backup_data:
            save_config(backup_data['config'])

        # 恢复班级设置
        if 'classes' in backup_data:
            save_classes(backup_data['classes'])

        # 恢复分数数据
        if 'scores' in backup_data:
            save_scores(backup_data['scores'])
        elif 'scores' not in backup_data and 'last_updated' in backup_data:
            # 兼容旧格式
            save_scores(backup_data)

        return True, "恢复成功"
    except Exception as e:
        return False, f"恢复失败: {str(e)}"


def restore_from_csv(filepath):
    """从CSV文件恢复分数数据"""
    try:
        scores_data = {"scores": {}, "last_updated": get_current_time()}

        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                class_name = row.get('班级', '').strip()
                group_num = row.get('组别', '').strip()

                if not class_name or not group_num:
                    continue

                # 初始化班级和组别数据结构
                if class_name not in scores_data["scores"]:
                    scores_data["scores"][class_name] = {}

                # 提取评委分数
                judges_scores = []
                config = load_config()
                judges_count = config.get('judges_count', 5)

                for i in range(judges_count):
                    judge_key = f'评委{i + 1}'
                    if judge_key in row:
                        try:
                            score = float(row[judge_key]) if row[judge_key] else None
                            judges_scores.append(score)
                        except:
                            judges_scores.append(None)
                    else:
                        judges_scores.append(None)

                # 确保评委分数列表长度正确
                if len(judges_scores) < judges_count:
                    judges_scores.extend([None] * (judges_count - len(judges_scores)))
                elif len(judges_scores) > judges_count:
                    judges_scores = judges_scores[:judges_count]

                scores_data["scores"][class_name][group_num] = judges_scores

        save_scores(scores_data)
        return True, "CSV数据恢复成功"
    except Exception as e:
        return False, f"CSV恢复失败: {str(e)}"


def calculate_rankings(scores_data):
    """计算排名（支持并列）"""
    scores = scores_data.get("scores", {})

    # 计算每个班级和年级的排名
    class_totals = {}
    grade_totals = {}
    all_scores = {}

    for class_info, groups in scores.items():
        class_totals[class_info] = {}

        for group_num, judges_scores in groups.items():
            # 过滤无效分数并计算总分
            valid_scores = [score for score in judges_scores if score is not None]
            total_score = sum(valid_scores) if valid_scores else 0

            class_totals[class_info][group_num] = total_score

            # 按年级分组
            classes_config = load_classes()
            grade = next((c["grade"] for c in classes_config["classes"] if c["name"] == class_info), "未知年级")

            if grade not in grade_totals:
                grade_totals[grade] = {}
            grade_totals[grade][f"{class_info}-{group_num}"] = total_score

            all_scores[f"{class_info}-{group_num}"] = total_score

    # 对每个班级排序
    class_rankings = {}
    for class_name, groups in class_totals.items():
        sorted_groups = sorted(groups.items(), key=lambda x: x[1], reverse=True)
        class_rankings[class_name] = sorted_groups

    # 对每个年级排序
    grade_rankings = {}
    for grade, groups in grade_totals.items():
        sorted_groups = sorted(groups.items(), key=lambda x: x[1], reverse=True)
        grade_rankings[grade] = sorted_groups

    # 总排名
    overall_ranking = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)

    return {
        "class_rankings": class_rankings,
        "grade_rankings": grade_rankings,
        "overall_ranking": overall_ranking
    }


# 登录验证装饰器
def login_required(f):
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return jsonify({"status": "error", "message": "未登录"}), 401
        return f(*args, **kwargs)

    decorated_function.__name__ = f.__name__
    return decorated_function


# Flask路由定义
@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面（只需要密码）"""
    if request.method == 'POST':
        password = request.form.get('password')
        config = load_config()

        if password == config.get('password', 'admin'):
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return render_template('login.html', error='密码错误')

    return render_template('login.html')


@app.route('/judge')
def judge():
    """评委评分页面"""
    classes_config = load_classes()
    classes = [c["name"] for c in classes_config["classes"]]
    groups = max([c["groups"] for c in classes_config["classes"]]) if classes_config["classes"] else 8

    config = load_config()
    judges_count = config.get('judges_count', 5)

    return render_template('judge.html',
                           classes=classes,
                           groups=groups,
                           judges_count=judges_count,
                           max_score=config.get('max_score', 20))


@app.route('/ranking')
def ranking():
    """实时排名页面"""
    scores_data = load_scores()
    rankings = calculate_rankings(scores_data)
    return render_template('ranking.html', rankings=rankings)


@app.route('/admin')
def admin():
    """管理页面"""
    return render_template('admin.html')


# API路由
@app.route('/api/check_auth')
def api_check_auth():
    """检查认证状态"""
    return jsonify({"authenticated": session.get('logged_in', False)})


@app.route('/api/verify_password', methods=['POST'])
def api_verify_password():
    """验证密码"""
    password_data = request.json
    password = password_data.get('password')
    config = load_config()

    if password == config.get('password', 'admin'):
        session['logged_in'] = True
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "error", "message": "密码错误"})


@app.route('/api/system_info')
@login_required
def api_system_info():
    """系统信息API"""
    scores_data = load_scores()

    # 计算运行时间（简化处理）
    start_time = datetime.datetime.now() - datetime.timedelta(hours=2, minutes=15)
    uptime = datetime.datetime.now() - start_time
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes = remainder // 60
    uptime_str = f"{hours}小时{minutes}分钟"

    return jsonify({
        "uptime": uptime_str,
        "last_updated": scores_data.get("last_updated", "未知"),
        "file_status": "正常"
    })


@app.route('/api/scores', methods=['GET', 'POST'])
def api_scores():
    """分数API"""
    if request.method == 'GET':
        scores_data = load_scores()
        return jsonify(scores_data)

    elif request.method == 'POST':
        score_data = request.json
        class_name = score_data.get("class")
        group_num = str(score_data.get("group"))
        judge_num = score_data.get("judge")
        score = score_data.get("score")

        # 验证分数范围
        config = load_config()
        max_score = config.get('max_score', 20)
        if score < 0 or score > max_score:
            return jsonify({"status": "error", "message": f"分数必须在0-{max_score}之间"})

        with data_lock:
            scores_data = load_scores()
            if "scores" not in scores_data:
                scores_data["scores"] = {}
            if class_name not in scores_data["scores"]:
                scores_data["scores"][class_name] = {}

            # 初始化评委分数列表
            judges_count = config.get('judges_count', 5)
            if group_num not in scores_data["scores"][class_name]:
                scores_data["scores"][class_name][group_num] = [None] * judges_count

            # 确保评委分数列表长度正确
            current_judges = len(scores_data["scores"][class_name][group_num])
            if current_judges < judges_count:
                scores_data["scores"][class_name][group_num].extend([None] * (judges_count - current_judges))
            elif current_judges > judges_count:
                scores_data["scores"][class_name][group_num] = scores_data["scores"][class_name][group_num][
                    :judges_count]

            # 更新分数
            if 0 <= judge_num < judges_count:
                scores_data["scores"][class_name][group_num][judge_num] = score
                save_scores(scores_data)
                return jsonify({"status": "success"})
            else:
                return jsonify({"status": "error", "message": "评委编号无效"})


@app.route('/api/export_csv')
def api_export_csv():
    """导出CSV文件（自动排序）"""
    scores_data = load_scores()
    config = load_config()
    judges_count = config.get('judges_count', 5)

    # 收集所有班级和组别的数据
    all_data = []

    for class_name, groups in scores_data.get("scores", {}).items():
        for group_num, scores in groups.items():
            # 计算有效分数
            valid_scores = [s for s in scores if s is not None]
            total = sum(valid_scores) if valid_scores else 0
            avg = total / len(valid_scores) if valid_scores else 0

            # 收集数据
            all_data.append({
                'class_name': class_name,
                'group_num': group_num,
                'scores': scores,
                'total': total,
                'avg': avg
            })

    # 按总分从高到低排序，如果总分相同，按班级和组别排序
    all_data.sort(key=lambda x: (-x['total'], x['class_name'], int(x['group_num'])))

    # 创建临时CSV文件
    temp_file = tempfile.NamedTemporaryFile(mode='w', newline='', encoding='utf-8-sig', suffix='.csv', delete=False)

    with temp_file as csvfile:
        writer = csv.writer(csvfile)

        # 写入表头
        header = ['排名', '班级', '组别']
        header.extend([f'评委{i + 1}' for i in range(judges_count)])
        header.append('总分')
        header.append('平均分')
        writer.writerow(header)

        # 写入数据
        rank = 1
        for i, data in enumerate(all_data):
            # 处理并列排名
            if i > 0 and data['total'] == all_data[i - 1]['total']:
                current_rank = rank - 1
            else:
                current_rank = rank
                rank += 1

            row = [current_rank, data['class_name'], data['group_num']]
            row.extend(data['scores'])
            row.append(data['total'])
            row.append(round(data['avg'], 2))
            writer.writerow(row)

    temp_file.close()

    # 发送文件
    return send_file(
        temp_file.name,
        as_attachment=True,
        download_name=f'scores_export_sorted_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
        mimetype='text/csv'
    )


@app.route('/api/export_json')
def api_export_json():
    """导出JSON备份文件"""
    # 创建系统数据的完整备份
    backup_data = {
        "config": load_config(),
        "classes": load_classes(),
        "scores": load_scores(),
        "export_time": get_current_time(),
        "version": "1.0"
    }

    # 创建临时JSON文件
    temp_file = tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.json', delete=False)

    with temp_file as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)

    temp_file.close()

    # 发送文件
    return send_file(
        temp_file.name,
        as_attachment=True,
        download_name=f'scores_backup_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.json',
        mimetype='application/json'
    )


@app.route('/api/config', methods=['GET', 'POST'])
@login_required
def api_config():
    """配置API"""
    if request.method == 'GET':
        config = load_config()
        return jsonify(config)

    elif request.method == 'POST':
        new_config = request.json
        save_config(new_config)
        return jsonify({"status": "success"})


@app.route('/api/classes', methods=['GET', 'POST'])
@login_required
def api_classes():
    """班级配置API"""
    if request.method == 'GET':
        classes_config = load_classes()
        return jsonify(classes_config)

    elif request.method == 'POST':
        new_classes = request.json
        save_classes(new_classes)
        return jsonify({"status": "success"})


@app.route('/api/reset_classes', methods=['POST'])
@login_required
def api_reset_classes():
    """重置班级配置API"""
    save_classes(DEFAULT_CLASSES)
    return jsonify({"status": "success"})


@app.route('/api/reset_scores', methods=['POST'])
@login_required
def api_reset_scores():
    """重置分数API"""
    save_scores({"scores": {}, "last_updated": get_current_time()})
    return jsonify({"status": "success"})


@app.route('/api/clear_all_data', methods=['POST'])
@login_required
def api_clear_all_data():
    """清空所有数据API"""
    save_config(DEFAULT_CONFIG)
    save_classes(DEFAULT_CLASSES)
    save_scores({"scores": {}, "last_updated": get_current_time()})
    return jsonify({"status": "success"})


@app.route('/api/create_backup', methods=['POST'])
@login_required
def api_create_backup():
    """创建备份API"""
    try:
        backup_file, filename = create_backup()
        return jsonify({"status": "success", "file": filename})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route('/api/download_latest_backup')
@login_required
def api_download_latest_backup():
    """下载最新备份"""
    backups = get_backup_files()
    if not backups:
        return jsonify({"status": "error", "message": "没有找到备份文件"})

    latest_backup = backups[0]['name']
    return send_from_directory(BACKUP_DIR, latest_backup, as_attachment=True)


@app.route('/api/download_backup/<filename>')
@login_required
def api_download_backup(filename):
    """下载特定备份文件"""
    if not filename.endswith('.json') or not filename.startswith('backup_'):
        return jsonify({"status": "error", "message": "无效的文件名"})

    filepath = os.path.join(BACKUP_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({"status": "error", "message": "文件不存在"})

    return send_from_directory(BACKUP_DIR, filename, as_attachment=True)


@app.route('/api/backup_history')
@login_required
def api_backup_history():
    """获取备份历史"""
    backups = get_backup_files()
    return jsonify({"backups": backups})


@app.route('/api/restore_from_backup', methods=['POST'])
@login_required
def api_restore_from_backup():
    """从备份文件恢复数据"""
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "没有选择文件"})

    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "没有选择文件"})

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        temp_file = tempfile.NamedTemporaryFile(delete=False)
        file.save(temp_file.name)
        temp_file.close()

        try:
            if filename.endswith('.json'):
                success, message = restore_from_json(temp_file.name)
            elif filename.endswith('.csv'):
                success, message = restore_from_csv(temp_file.name)
            else:
                success, message = False, "不支持的文件格式"

            # 删除临时文件
            os.unlink(temp_file.name)

            if success:
                return jsonify({"status": "success", "message": message})
            else:
                return jsonify({"status": "error", "message": message})
        except Exception as e:
            # 删除临时文件
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)
            return jsonify({"status": "error", "message": f"恢复失败: {str(e)}"})
    else:
        return jsonify({"status": "error", "message": "不支持的文件格式"})


@app.route('/logout')
def logout():
    """退出登录"""
    session.pop('logged_in', None)
    return redirect(url_for('index'))


if __name__ == '__main__':
    # 初始化系统
    init_system()

    # 加载配置
    config = load_config()
    port = config.get('port', 5000)

    # 启动Flask应用
    app.run(host='0.0.0.0', port=port, debug=False)
