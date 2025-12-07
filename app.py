# -*- coding: utf-8 -*-
"""
供水抢修工程工单自动填表系统
"""
import streamlit as st
import streamlit.components.v1 as components
import os
import io
import zipfile
from datetime import datetime, date, time, timedelta
import calendar
from document_generator import generate_all_documents
import json
import hashlib

# 数据库模块
try:
    from database import save_work_order, get_work_orders, get_work_order_detail, delete_work_order, test_connection, init_supabase
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False

# ============ 用户配置 ============
# 用户账号配置 (密码使用SHA256加密存储)
# 默认账号: admin / admin123
USERS = {
    "admin": {
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "name": "管理员",
        "role": "admin"
    },
    "user": {
        "password_hash": hashlib.sha256("user123".encode()).hexdigest(),
        "name": "普通用户",
        "role": "user"
    },
    "石滩": {
        "password_hash": hashlib.sha256("shitan2025".encode()).hexdigest(),
        "name": "石滩服务部",
        "role": "user"
    }
}


def verify_password(username, password):
    """验证用户密码"""
    if username in USERS:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        return USERS[username]["password_hash"] == password_hash
    return False


def get_user_info(username):
    """获取用户信息"""
    return USERS.get(username, {})


def init_session_state():
    """初始化session状态"""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""


def login_page():
    """显示登录页面"""
    st.markdown("""
    <style>
        /* 登录页面专用样式 */
        .login-container {
            max-width: 420px;
            margin: 60px auto;
            padding: 40px;
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(3, 105, 161, 0.15);
        }
        
        .login-header {
            text-align: center;
            margin-bottom: 36px;
        }
        
        .login-logo {
            width: 90px;
            height: 90px;
            background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 100%);
            border-radius: 24px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 48px;
            margin: 0 auto 20px auto;
            box-shadow: 0 10px 30px rgba(3, 105, 161, 0.3);
        }
        
        .login-title {
            font-size: 1.6rem;
            font-weight: 700;
            color: #0369a1;
            margin-bottom: 8px;
        }
        
        .login-subtitle {
            font-size: 0.95rem;
            color: #64748b;
        }
        
        .login-form-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #1e293b;
            margin-bottom: 20px;
            text-align: center;
        }
        
        /* 美化输入框 */
        .stTextInput > div > div > input {
            border-radius: 12px !important;
            border: 2px solid #e2e8f0 !important;
            padding: 12px 16px !important;
            font-size: 1rem !important;
            transition: all 0.3s ease !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #0ea5e9 !important;
            box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.15) !important;
        }
        
        /* 登录按钮 */
        .login-btn-container button {
            width: 100%;
            background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 14px 24px !important;
            font-size: 1.05rem !important;
            font-weight: 600 !important;
            cursor: pointer !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 15px rgba(3, 105, 161, 0.3) !important;
        }
        
        .login-btn-container button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(3, 105, 161, 0.4) !important;
        }
        
        .login-footer {
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e2e8f0;
            color: #94a3b8;
            font-size: 0.85rem;
        }
        
        .login-hint {
            background: #f0f9ff;
            border-radius: 12px;
            padding: 16px;
            margin-top: 24px;
            border-left: 4px solid #0ea5e9;
        }
        
        .login-hint-title {
            font-weight: 600;
            color: #0369a1;
            margin-bottom: 8px;
            font-size: 0.9rem;
        }
        
        .login-hint-text {
            color: #64748b;
            font-size: 0.85rem;
            line-height: 1.6;
        }
        
        /* 隐藏Streamlit默认元素 */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* 调整登录页面背景 */
        .stApp {
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 50%, #bae6fd 100%) !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # 居中显示登录表单
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div class="login-container">
            <div class="login-header">
                <div class="login-logo">💧</div>
                <div class="login-title">供水抢修工程工单系统</div>
                <div class="login-subtitle">广州市增城自来水有限公司</div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="login-form-title">👤 用户登录</div>', unsafe_allow_html=True)
        
        # 登录表单
        username = st.text_input("用户名", placeholder="请输入用户名", key="login_username")
        password = st.text_input("密码", type="password", placeholder="请输入密码", key="login_password")
        
        st.markdown('<div class="login-btn-container">', unsafe_allow_html=True)
        if st.button("🔐 登 录", use_container_width=True, type="primary"):
            if username and password:
                if verify_password(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.user_name = get_user_info(username).get("name", username)
                    st.success(f"✅ 登录成功！欢迎您，{st.session_state.user_name}")
                    st.rerun()
                else:
                    st.error("❌ 用户名或密码错误，请重试")
            else:
                st.warning("⚠️ 请输入用户名和密码")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 登录提示
        st.markdown("""
            <div class="login-hint">
                <div class="login-hint-title">💡 登录提示</div>
                <div class="login-hint-text">
                    默认账号：admin / admin123<br>
                    如忘记密码，请联系系统管理员
                </div>
            </div>
            <div class="login-footer">
                © 2025 广州市增城自来水有限公司<br>
                供水服务部 · 技术支持
            </div>
        </div>
        """, unsafe_allow_html=True)


def logout():
    """登出功能"""
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_name = ""
    st.rerun()


def get_project_code_date(construction_date):
    """
    计算工程编号中的日期部分
    规则：取施工日期所在周的周六，如果周六跨月则使用当月最后一天
    """
    # 计算到本周周六需要的天数 (周一=0, 周日=6, 周六=5)
    weekday = construction_date.weekday()
    days_to_saturday = (5 - weekday) % 7
    if days_to_saturday == 0 and weekday != 5:
        days_to_saturday = 7
    
    saturday = construction_date + timedelta(days=days_to_saturday)
    
    # 如果周六跨月了，使用当月最后一天
    if saturday.month != construction_date.month:
        last_day = calendar.monthrange(construction_date.year, construction_date.month)[1]
        saturday = date(construction_date.year, construction_date.month, last_day)
    
    return saturday


def generate_project_code(construction_date):
    """生成工程编号"""
    code_date = get_project_code_date(construction_date)
    return f"增水施工-石滩-{code_date.strftime('%Y%m%d')}01"


def generate_preview_html(form_data, projects):
    """生成预览HTML，包含打印功能 - 显示完整文档内容"""
    
    # 格式化日期
    project_date_str = form_data["project_date"].strftime("%Y年%m月%d日")
    # 开工日期为第一个工程的施工日期
    first_construction_date = projects[0].get("construction_date", form_data["start_date"]) if projects else form_data["start_date"]
    start_date_str = first_construction_date.strftime("%Y年%m月%d日") if hasattr(first_construction_date, 'strftime') else str(first_construction_date)
    
    # 处理工程名称、施工地点、施工情况（单个不加序号）
    if len(projects) == 1:
        project_names = projects[0].get("project_name", "")
        locations = projects[0].get("location", "")
        construction_descs = projects[0].get("construction_desc", "")
    else:
        project_names = "<br>".join([f"{i+1}. {p.get('project_name', '')}" for i, p in enumerate(projects)])
        locations = "<br>".join([f"{i+1}. {p.get('location', '')}" for i, p in enumerate(projects)])
        construction_descs = "<br>".join([f"{i+1}. {p.get('construction_desc', '')}" for i, p in enumerate(projects)])
    
    # 管材和管径（去重并保持顺序）
    materials = []
    for p in projects:
        if p.get("material") and p["material"] not in materials:
            materials.append(p["material"])
    diameters = []
    for p in projects:
        if p.get("diameter") and p["diameter"] not in diameters:
            diameters.append(p["diameter"])
    
    # 是否涉及
    involves_install = "☑是 &nbsp;&nbsp;&nbsp; 否" if form_data["involves_installation"] else "是 &nbsp;&nbsp;&nbsp; ☑否"
    involves_sub = "☑是 &nbsp;&nbsp;&nbsp; 否" if form_data["involves_subcontract"] else "是 &nbsp;&nbsp;&nbsp; ☑否"
    
    # 计算预览高度
    num_projects = len(projects)
    preview_height = 800 + num_projects * 1200  # 基础高度 + 每个工程的高度
    
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @media print {{
                .no-print {{ display: none !important; }}
                body {{ margin: 0; padding: 10mm; }}
                .page-break {{ page-break-before: always; }}
            }}
            body {{
                font-family: "SimSun", "宋体", serif;
                font-size: 11pt;
                line-height: 1.5;
                padding: 20px;
                background: white;
            }}
            .print-btn {{
                background: linear-gradient(135deg, #4a90d9 0%, #357abd 100%);
                color: white;
                border: none;
                padding: 10px 25px;
                font-size: 14px;
                border-radius: 8px;
                cursor: pointer;
                margin: 8px 5px;
            }}
            .print-btn:hover {{
                background: linear-gradient(135deg, #357abd 0%, #2868a6 100%);
            }}
            .document {{
                max-width: 210mm;
                margin: 20px auto;
                padding: 20px;
                border: 1px solid #ccc;
                background: white;
            }}
            .title {{
                text-align: center;
                font-size: 16pt;
                font-weight: bold;
                color: #1a3c6e;
                margin-bottom: 15px;
            }}
            .subtitle {{
                text-align: left;
                font-size: 10pt;
                margin-bottom: 10px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 15px;
            }}
            td, th {{
                border: 1px solid #000;
                padding: 6px;
                text-align: center;
                vertical-align: middle;
                font-size: 10pt;
            }}
            .left-align {{
                text-align: left;
            }}
            .label {{
                background: #f5f5f5;
                font-weight: bold;
                width: 20%;
            }}
            .section-title {{
                background: #e8f4fc;
                font-weight: bold;
                text-align: center;
            }}
            .note {{
                font-size: 9pt;
                text-align: left;
                margin-top: 10px;
                color: #333;
            }}
            h3 {{
                color: #1a3c6e;
                border-bottom: 2px solid #4a90d9;
                padding-bottom: 5px;
                font-size: 14pt;
                margin-top: 25px;
            }}
            .photo-box {{
                border: 1px dashed #999;
                height: 120px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #999;
                background: #fafafa;
            }}
        </style>
    </head>
    <body>
        <div class="no-print" style="text-align: center; margin-bottom: 20px; padding: 15px; background: #f0f7ff; border-radius: 10px;">
            <button class="print-btn" onclick="window.print()">🖨️ 打印全部文档</button>
            <button class="print-btn" onclick="printSection('doc1')">📄 打印附件2</button>
            <button class="print-btn" onclick="printSection('doc2')">📄 打印附件6</button>
            <button class="print-btn" onclick="printSection('doc3')">📷 打印附件7</button>
        </div>
        
        <!-- 附件2 施工工单 -->
        <div class="document" id="doc1">
            <div style="text-align: left; font-size: 12pt;">附件2</div>
            <div class="title">广州市增城自来水有限公司施工工单</div>
            <div class="subtitle">
                日 期：{project_date_str} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
                工程编号：{form_data["project_code"]}
            </div>
            <table>
                <tr>
                    <td class="label">现场负责人</td>
                    <td>{form_data["site_manager"]}</td>
                    <td class="label">开工日期</td>
                    <td>{start_date_str}</td>
                </tr>
                <tr>
                    <td class="label">工程名称</td>
                    <td colspan="3" class="left-align">{project_names}</td>
                </tr>
                <tr>
                    <td class="label">施工地点</td>
                    <td colspan="3" class="left-align">{locations}</td>
                </tr>
                <tr>
                    <td class="label">管材</td>
                    <td>{"、".join(materials)}</td>
                    <td class="label">管径（mm）</td>
                    <td>{"、".join(diameters)}</td>
                </tr>
                <tr>
                    <td class="label">供水服务部自行<br>组织施工情况</td>
                    <td colspan="3" class="left-align">{construction_descs}</td>
                </tr>
                <tr>
                    <td class="label">是否涉及安装公司人员</td>
                    <td colspan="3">{involves_install}</td>
                </tr>
                <tr>
                    <td class="label">安装公司施工情况</td>
                    <td colspan="3">{form_data.get("installation_desc", "")}</td>
                </tr>
                <tr>
                    <td class="label">是否涉及分包单位</td>
                    <td colspan="3">{involves_sub}</td>
                </tr>
                <tr>
                    <td class="label">安装公司现场负责人</td>
                    <td></td>
                    <td class="label">供水服务部经理</td>
                    <td></td>
                </tr>
                <tr>
                    <td class="label">安装公司经理</td>
                    <td></td>
                    <td class="label">信息技术部经理</td>
                    <td></td>
                </tr>
            </table>
            <div class="note">
                备注：1、该表由供水服务部现场负责人填写。<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2、涉及到分包单位，安装公司需填写《广州市增城自来水安装工程有限公司施工工单》。<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;3、DN400以上供水管道需信息技术部经理签字确认。
            </div>
        </div>
        
        <!-- 附件6 签证记录表 -->
        <div class="document" id="doc2">
            <div style="text-align: left; font-size: 12pt;">附件6</div>
            <div class="title">爆漏抢修施工情况及签证记录表</div>
    '''
    
    # 为每个工程生成完整的签证表
    for idx, p in enumerate(projects):
        construction_date = p.get("construction_date", form_data["project_date"])
        if hasattr(construction_date, 'strftime'):
            construction_date_str = construction_date.strftime("%Y年%m月%d日")
        else:
            construction_date_str = str(construction_date)
        
        # 时间格式化
        def format_time(t, d):
            if t and hasattr(t, 'hour'):
                if hasattr(d, 'strftime'):
                    return f"{d.year}年{d.month}月{d.day}日 {t.hour}时{t.minute:02d}分"
            return ""
        
        valve_close = format_time(p.get("valve_close_time"), construction_date)
        repair_complete = format_time(p.get("repair_complete_time"), construction_date)
        valve_open = format_time(p.get("valve_open_time"), construction_date)
        restore = format_time(p.get("restore_time"), construction_date)
        road_repair = format_time(p.get("road_repair_time"), construction_date)
        
        # 安全工作
        safety = p.get("safety", {})
        enclosure = "☑是 &nbsp; 否" if safety.get("full_enclosure", True) else "是 &nbsp; ☑否"
        helmet = "☑全 &nbsp; 不全" if safety.get("safety_helmet", True) else "全 &nbsp; ☑不全"
        light = "☑是 &nbsp; 否" if safety.get("safety_light", True) else "是 &nbsp; ☑否"
        support = "☑是 &nbsp; 否" if safety.get("work_support", True) else "是 &nbsp; ☑否"
        
        # 安装公司设备列表
        equipment_html = ""
        for eq in p.get("equipment", []):
            arrive = eq.get('arrive_time')
            leave = eq.get('leave_time')
            arrive_str = f"{arrive.hour}:{arrive.minute:02d}" if arrive else ""
            leave_str = f"{leave.hour}:{leave.minute:02d}" if leave else ""
            equipment_html += f"<tr><td>{eq.get('name', '')}</td><td>{eq.get('model', '')}</td><td>{eq.get('quantity', '')}</td><td>{arrive_str}</td><td>{leave_str}</td></tr>"
        if not equipment_html:
            equipment_html = "<tr><td></td><td></td><td></td><td></td><td></td></tr>"
        
        # 材料列表
        materials_html = ""
        for mat in p.get("materials", []):
            materials_html += f"<tr><td>{mat.get('name', '')}</td><td>{mat.get('model', '')}</td><td>{mat.get('quantity', '')}</td><td>{mat.get('unit', '')}</td><td></td></tr>"
        
        # 补充空行
        for _ in range(max(0, 3 - len(p.get("materials", [])))):
            materials_html += "<tr><td></td><td></td><td></td><td></td><td></td></tr>"
        
        # 分包单位（土石方）设备
        earth_equipment_html = ""
        for ee in p.get("earth_equipment", []):
            arrive = ee.get('arrive_time')
            leave = ee.get('leave_time')
            arrive_str = f"{arrive.hour}:{arrive.minute:02d}" if arrive else ""
            leave_str = f"{leave.hour}:{leave.minute:02d}" if leave else ""
            earth_equipment_html += f"<tr><td>{ee.get('name', '')}</td><td>{ee.get('model', '')}</td><td>{ee.get('quantity', '')}</td><td>{arrive_str}</td><td>{leave_str}</td></tr>"
        if not earth_equipment_html:
            earth_equipment_html = "<tr><td></td><td></td><td></td><td></td><td></td></tr>"
        
        # 分包单位（土石方）材料
        earth_materials_html = ""
        for em in p.get("earth_materials", []):
            earth_materials_html += f"<tr><td>{em.get('name', '')}</td><td>{em.get('model', '')}</td><td>{em.get('quantity', '')}</td><td>{em.get('unit', '')}</td><td></td></tr>"
        if not earth_materials_html:
            earth_materials_html = "<tr><td></td><td></td><td></td><td></td><td></td></tr>"
        
        html += f'''
            <div style="margin-top: 20px; {'page-break-before: always;' if idx > 0 else ''}">
                <h3>附件6.{idx+1} - {p.get("project_name", "")}</h3>
                <div class="subtitle">
                    日 期：{project_date_str} &nbsp;&nbsp;&nbsp;&nbsp;
                    工程编号：{form_data["project_code"]}
                </div>
                
                <!-- 基本信息 -->
                <table>
                    <tr>
                        <td class="label">工程名称</td>
                        <td colspan="5">{p.get("project_name", "")}</td>
                    </tr>
                    <tr>
                        <td class="label">施工日期</td>
                        <td colspan="5">{construction_date_str}</td>
                    </tr>
                    <tr>
                        <td class="label">施工地点</td>
                        <td colspan="5">{p.get("location", "")}</td>
                    </tr>
                </table>
                
                <!-- 安全工作 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="4">安全工作</td>
                    </tr>
                    <tr>
                        <td class="label">是否全密扣围闭</td>
                        <td>{enclosure}</td>
                        <td class="label">安全指示灯</td>
                        <td>{light}</td>
                    </tr>
                    <tr>
                        <td class="label">佩戴安全帽</td>
                        <td>{helmet}</td>
                        <td class="label">工作位支护</td>
                        <td>{support}</td>
                    </tr>
                </table>
                
                <!-- 安装公司设备 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="5">安装公司 - 设备</td>
                    </tr>
                    <tr>
                        <td class="label">设备名称</td>
                        <td class="label">型号规格</td>
                        <td class="label">数量</td>
                        <td class="label">到场时间</td>
                        <td class="label">退场时间</td>
                    </tr>
                    {equipment_html}
                </table>
                
                <!-- 安装公司材料 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="5">安装公司 - 材料使用</td>
                    </tr>
                    <tr>
                        <td class="label">材料名称</td>
                        <td class="label">型号</td>
                        <td class="label">数量</td>
                        <td class="label">单位</td>
                        <td class="label">备注</td>
                    </tr>
                    {materials_html}
                </table>
                
                <!-- 安装公司签证人工 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="3">安装公司 - 签证人工</td>
                    </tr>
                    <tr>
                        <td class="label">工种</td>
                        <td class="label">数量（工日）</td>
                        <td class="label">备注</td>
                    </tr>
                    <tr>
                        <td>{p.get('install_labor', {}).get('type', '')}</td>
                        <td>{p.get('install_labor', {}).get('days', '')}</td>
                        <td>{p.get('install_labor', {}).get('note', '')}</td>
                    </tr>
                </table>
                
                <!-- 分包单位（管道安装） -->
                <table>
                    <tr>
                        <td class="section-title" colspan="3">分包单位（管道安装）- 签证人工</td>
                    </tr>
                    <tr>
                        <td class="label">工种</td>
                        <td class="label">数量（工日）</td>
                        <td class="label">备注</td>
                    </tr>
                    <tr>
                        <td>{p.get('pipe_labor', {}).get('type', '')}</td>
                        <td>{p.get('pipe_labor', {}).get('days', '')}</td>
                        <td>{p.get('pipe_labor', {}).get('note', '')}</td>
                    </tr>
                </table>
                
                <!-- 分包单位（土石方）设备 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="5">分包单位（土石方）- 设备</td>
                    </tr>
                    <tr>
                        <td class="label">设备名称</td>
                        <td class="label">型号规格</td>
                        <td class="label">数量</td>
                        <td class="label">到场时间</td>
                        <td class="label">退场时间</td>
                    </tr>
                    {earth_equipment_html}
                </table>
                
                <!-- 分包单位（土石方）材料 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="5">分包单位（土石方）- 材料</td>
                    </tr>
                    <tr>
                        <td class="label">材料名称</td>
                        <td class="label">型号</td>
                        <td class="label">数量</td>
                        <td class="label">单位</td>
                        <td class="label">备注</td>
                    </tr>
                    {earth_materials_html}
                </table>
                
                <!-- 土石方情况 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="5">土石方情况</td>
                    </tr>
                    <tr>
                        <td class="label">长(m)</td>
                        <td class="label">宽(m)</td>
                        <td class="label">高(m)</td>
                        <td class="label">合计(m³)</td>
                        <td class="label">备注</td>
                    </tr>
                    <tr>
                        <td>{p.get('earthwork', {}).get('length', '')}</td>
                        <td>{p.get('earthwork', {}).get('width', '')}</td>
                        <td>{p.get('earthwork', {}).get('height', '')}</td>
                        <td>{p.get('earthwork', {}).get('total', 0):.2f}</td>
                        <td></td>
                    </tr>
                </table>
                
                <!-- 分包单位（土石方）签证人工 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="3">分包单位（土石方）- 签证人工</td>
                    </tr>
                    <tr>
                        <td class="label">工种</td>
                        <td class="label">数量（工日）</td>
                        <td class="label">备注</td>
                    </tr>
                    <tr>
                        <td>{p.get('earth_labor', {}).get('type', '')}</td>
                        <td>{p.get('earth_labor', {}).get('days', '')}</td>
                        <td>{p.get('earth_labor', {}).get('note', '')}</td>
                    </tr>
                </table>
                
                <!-- 时间节点 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="2">时间节点</td>
                    </tr>
                    <tr><td class="label">关阀时间</td><td>{valve_close}</td></tr>
                    <tr><td class="label">管道修复完成时间</td><td>{repair_complete}</td></tr>
                    <tr><td class="label">开阀时间</td><td>{valve_open}</td></tr>
                    <tr><td class="label">恢复正常供水时间</td><td>{restore}</td></tr>
                    <tr><td class="label">道路等现场修复完成时间</td><td>{road_repair}</td></tr>
                </table>
                
                <!-- 签字确认 -->
                <table>
                    <tr>
                        <td class="section-title" colspan="2">签字确认</td>
                    </tr>
                    <tr><td class="label">供水服务部现场负责人</td><td></td></tr>
                    <tr><td class="label">安装公司现场负责人</td><td></td></tr>
                    <tr><td class="label">分包单位现场负责人</td><td></td></tr>
                    <tr><td class="label">信息技术部现场负责人</td><td></td></tr>
                    <tr><td class="label">管网运维部现场负责人</td><td></td></tr>
                </table>
            </div>
        '''
    
    html += '''
            <div class="note" style="margin-top: 15px;">
                备注：1、该表由供水服务部现场负责人填写。<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;DN100以上供水管道爆漏抢修需信息技术部现场负责人签字确认，DN400及以上供水管道爆漏抢修需管网运维部现场负责人签字确认。
            </div>
        </div>
        
        <!-- 附件7 施工图片 -->
        <div class="document" id="doc3">
            <div style="text-align: left; font-size: 12pt;">附件7</div>
            <div class="title">施工图片</div>
            <div class="subtitle">
                日 期：''' + project_date_str + ''' &nbsp;&nbsp;&nbsp;&nbsp;
                工程编号：''' + form_data["project_code"] + '''
            </div>
    '''
    
    # 为每个工程添加图片区域
    for idx, p in enumerate(projects):
        html += f'''
            <div style="margin-top: 20px; {'page-break-before: always;' if idx > 0 else ''}">
                <h3>{idx+1}. {p.get("project_name", "")}</h3>
                <p>施工地点：{p.get("location", "")}</p>
                <table>
                    <tr>
                        <td style="width: 50%;">
                            <div class="photo-box">【施工前】<br>请在此处插入图片</div>
                        </td>
                        <td style="width: 50%;">
                            <div class="photo-box">【施工中】<br>请在此处插入图片</div>
                        </td>
                    </tr>
                    <tr>
                        <td>
                            <div class="photo-box">【施工后】<br>请在此处插入图片</div>
                        </td>
                        <td>
                            <div class="photo-box">【修复完成】<br>请在此处插入图片</div>
                        </td>
                    </tr>
                </table>
            </div>
        '''
    
    html += '''
        </div>
        
        <script>
            function printSection(sectionId) {
                var content = document.getElementById(sectionId).innerHTML;
                var printWindow = window.open('', '_blank');
                printWindow.document.write('<html><head><title>打印</title>');
                printWindow.document.write('<style>');
                printWindow.document.write('body { font-family: "SimSun", "宋体", serif; font-size: 11pt; padding: 20px; }');
                printWindow.document.write('.title { text-align: center; font-size: 16pt; font-weight: bold; color: #1a3c6e; margin-bottom: 15px; }');
                printWindow.document.write('table { width: 100%; border-collapse: collapse; margin-bottom: 15px; }');
                printWindow.document.write('td, th { border: 1px solid #000; padding: 6px; text-align: center; vertical-align: middle; font-size: 10pt; }');
                printWindow.document.write('.left-align { text-align: left; }');
                printWindow.document.write('.label { background: #f5f5f5; font-weight: bold; width: 20%; }');
                printWindow.document.write('.section-title { background: #e8f4fc; font-weight: bold; text-align: center; }');
                printWindow.document.write('.note { font-size: 9pt; text-align: left; }');
                printWindow.document.write('h3 { color: #1a3c6e; border-bottom: 2px solid #4a90d9; padding-bottom: 5px; }');
                printWindow.document.write('.photo-box { border: 1px dashed #999; height: 120px; display: flex; align-items: center; justify-content: center; color: #999; }');
                printWindow.document.write('</style></head><body>');
                printWindow.document.write(content);
                printWindow.document.write('</body></html>');
                printWindow.document.close();
                printWindow.print();
            }
        </script>
    </body>
    </html>
    '''
    
    return html

# 页面配置
st.set_page_config(
    page_title="供水抢修工程工单系统",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化登录状态
init_session_state()

# 检查是否已登录
if not st.session_state.logged_in:
    login_page()
    st.stop()  # 未登录则停止执行后续代码

# ============ 以下为登录后的主界面 ============

# 自定义样式 - 现代化UI设计
st.markdown("""
<style>
    /* 导入Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* 隐藏Streamlit默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Streamlit顶部header - 设置为白色/透明 */
    header[data-testid="stHeader"],
    .stApp > header {
        background: transparent !important;
        background-color: transparent !important;
    }
    
    /* 隐藏Deploy按钮但保留其他功能 */
    [data-testid="stToolbar"] {
        background: transparent !important;
    }
    
    [data-testid="stToolbar"] button[kind="header"] {
        visibility: hidden;
    }
    
    /* 确保顶部区域不是黑色 */
    .stApp {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%) !important;
    }
    
    /* 彻底减少顶部空白 */
    .stApp > header,
    header[data-testid="stHeader"] {
        height: 0 !important;
        min-height: 0 !important;
        max-height: 0 !important;
        padding: 0 !important;
        margin: 0 !important;
        overflow: hidden !important;
    }
    
    .block-container {
        padding-top: 0.5rem !important;
        margin-top: 0 !important;
        max-width: 100% !important;
    }
    
    [data-testid="stAppViewContainer"] {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }
    
    [data-testid="stAppViewContainer"] > section > div {
        padding-top: 0 !important;
    }
    
    .stApp [data-testid="stAppViewBlockContainer"] {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }
    
    /* 主内容区域顶部 */
    section.main > div:first-child {
        padding-top: 0 !important;
    }
    
    [data-testid="stVerticalBlock"] > div:first-child {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }
    
    /* 去除可能的额外间距 */
    .element-container:first-child {
        margin-top: 0 !important;
        padding-top: 0 !important;
    }
    
    /* 保持侧边栏按钮可见 - 已在下方强化 */
    
    /* 全局样式 */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* 清爽的浅色背景 */
    .stApp {
        background: linear-gradient(180deg, #f0f9ff 0%, #e0f2fe 50%, #f0f9ff 100%);
        background-attachment: fixed;
    }
    
    [data-testid="stMainBlockContainer"] {
        position: relative;
        z-index: 1;
    }
    
    /* 头部卡片 - 蓝色系 */
    .glass-header {
        background: linear-gradient(135deg, #0369a1 0%, #0284c7 50%, #0ea5e9 100%);
        border-radius: 20px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(3, 105, 161, 0.25);
        position: relative;
        overflow: hidden;
    }
    
    .glass-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 100%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
        pointer-events: none;
    }
    
    .header-content {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 24px;
        position: relative;
        z-index: 1;
    }
    
    .logo-container {
        width: 80px;
        height: 80px;
        background: rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 42px;
        border: 2px solid rgba(255, 255, 255, 0.3);
    }
    
    .title-area {
        text-align: left;
    }
    
    .company-title {
        font-size: 1rem;
        font-weight: 500;
        color: rgba(255, 255, 255, 0.9);
        letter-spacing: 3px;
        margin-bottom: 6px;
    }
    
    .system-name {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: 1px;
    }
    
    .header-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        color: white;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
        margin-top: 10px;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    /* 区块标题 - 蓝色系 */
    .section-title {
        background: white;
        border-radius: 14px;
        padding: 14px 20px;
        margin: 1.5rem 0 1rem 0;
        display: flex;
        align-items: center;
        gap: 12px;
        color: #0369a1;
        font-weight: 600;
        font-size: 1.05rem;
        box-shadow: 0 2px 12px rgba(3, 105, 161, 0.1);
        border-left: 4px solid #0ea5e9;
    }
    
    .section-icon {
        width: 36px;
        height: 36px;
        background: linear-gradient(135deg, #0ea5e9, #0284c7);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
    }
    
    /* 玻璃态卡片 */
    .glass-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 24px;
        margin: 16px 0;
        box-shadow: 
            0 10px 40px rgba(0, 0, 0, 0.1),
            0 0 0 1px rgba(255, 255, 255, 0.5);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-4px);
        box-shadow: 
            0 20px 60px rgba(0, 0, 0, 0.15),
            0 0 0 1px rgba(255, 255, 255, 0.6);
    }
    
    /* 统计卡片 */
    .stats-row {
        display: flex;
        gap: 16px;
        margin: 1.5rem 0;
    }
    
    .stat-item {
        flex: 1;
        background: white;
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        border: 1px solid #e0f2fe;
        box-shadow: 0 4px 15px rgba(3, 105, 161, 0.08);
        transition: all 0.3s ease;
    }
    
    .stat-item:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 25px rgba(3, 105, 161, 0.15);
        border-color: #0ea5e9;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: 700;
        color: #0369a1;
    }
    
    .stat-label {
        color: #64748b;
        font-size: 0.85rem;
        font-weight: 500;
        margin-top: 6px;
    }
    
    /* 侧边栏 - 简洁白色风格 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border-right: 1px solid #e2e8f0;
    }
    
    /* ========== 禁用侧边栏收起功能 ========== */
    /* 隐藏收起按钮 - 防止用户收起侧边栏 */
    button[data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapseButton"],
    button[kind="headerNoPadding"],
    header button[aria-label=""],
    .stApp > header button {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }
    
    /* 确保侧边栏始终可见 */
    [data-testid="stSidebar"] {
        transform: none !important;
        left: 0 !important;
        width: 21rem !important;
        min-width: 21rem !important;
    }
    
    /* 如果侧边栏被隐藏，强制显示 */
    [data-testid="stSidebar"][aria-expanded="false"] {
        transform: none !important;
        width: 21rem !important;
    }
    
    .sidebar-section {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border-radius: 12px;
        padding: 12px 14px;
        margin: 10px 0;
        border: 1px solid #bae6fd;
    }
    
    .sidebar-label {
        color: #0369a1 !important;
        font-weight: 600;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    [data-testid="stSidebar"] label {
        color: #334155 !important;
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stDateInput input {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 10px 12px;
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stTextInput input:focus,
    [data-testid="stSidebar"] .stDateInput input:focus {
        border-color: #0ea5e9;
        box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.1);
    }
    
    [data-testid="stSidebar"] hr {
        border-color: #e2e8f0;
        margin: 16px 0;
    }
    
    /* 按钮 - 蓝色系 */
    .stButton>button {
        background: linear-gradient(135deg, #0284c7 0%, #0ea5e9 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 0.9rem;
        transition: all 0.2s ease;
        box-shadow: 0 4px 15px rgba(14, 165, 233, 0.3);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(14, 165, 233, 0.4);
        background: linear-gradient(135deg, #0369a1 0%, #0284c7 100%);
    }
    
    .stButton>button:active {
        transform: translateY(0);
    }
    
    .stButton>button[kind="primary"] {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
    }
    
    .stButton>button[kind="primary"]:hover {
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
        background: linear-gradient(135deg, #047857 0%, #059669 100%);
    }
    
    /* 输入框 */
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea,
    .stNumberInput>div>div>input,
    .stNumberInput input {
        background: white !important;
        background-color: white !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 10px;
        padding: 12px 14px;
        font-size: 0.9rem;
        transition: all 0.2s ease;
        color: #1e293b !important;
    }
    
    .stTextInput>div>div>input:focus,
    .stTextArea>div>div>textarea:focus {
        border-color: #0ea5e9 !important;
        box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.1);
    }
    
    /* 下拉框和选择框 */
    .stSelectbox>div>div,
    .stSelectbox [data-baseweb="select"],
    .stSelectbox [data-baseweb="select"] > div,
    [data-baseweb="select"],
    [data-baseweb="popover"] {
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        background: white !important;
        background-color: white !important;
    }
    
    /* 数字输入框特别修复 */
    .stNumberInput [data-baseweb="input"],
    .stNumberInput [data-baseweb="base-input"],
    [data-baseweb="input"],
    [data-baseweb="base-input"] {
        background: white !important;
        background-color: white !important;
        color: #1e293b !important;
    }
    
    /* 时间选择器 */
    .stTimeInput [data-baseweb="select"],
    .stTimeInput [data-baseweb="select"] > div {
        background: white !important;
        background-color: white !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] > details > summary {
        background: white !important;
        background-color: white !important;
        border-radius: 12px;
        font-weight: 600;
        color: #0369a1 !important;
        border: 1px solid #e0f2fe;
        transition: all 0.2s ease;
    }
    
    .streamlit-expanderHeader:hover,
    [data-testid="stExpander"] summary:hover {
        background: #f0f9ff !important;
        background-color: #f0f9ff !important;
        border-color: #0ea5e9;
    }
    
    .streamlit-expanderContent,
    [data-testid="stExpander"] > details > div {
        background: white !important;
        background-color: white !important;
        border: 1px solid #e0f2fe;
        border-radius: 0 0 12px 12px;
        border-top: none;
        padding: 1.2rem;
    }
    
    /* Expander 图标 */
    [data-testid="stExpander"] svg {
        color: #0369a1 !important;
    }
    
    /* 项目清单 */
    .project-list-modern {
        background: white;
        border-radius: 14px;
        padding: 16px;
        margin: 12px 0;
        border: 1px solid #e0f2fe;
        box-shadow: 0 2px 10px rgba(3, 105, 161, 0.06);
    }
    
    .project-item {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 14px;
        margin: 6px 0;
        background: #f8fafc;
        border-radius: 10px;
        transition: all 0.2s ease;
        border: 1px solid transparent;
    }
    
    .project-item:hover {
        background: #f0f9ff;
        border-color: #bae6fd;
        transform: translateX(4px);
    }
    
    .project-number {
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #0284c7, #0ea5e9);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 700;
        font-size: 0.85rem;
    }
    
    .project-info {
        flex: 1;
    }
    
    .project-name {
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 2px;
        font-size: 0.95rem;
    }
    
    .project-meta {
        font-size: 0.8rem;
        color: #64748b;
        display: flex;
        gap: 12px;
    }
    
    /* 工程管理区 */
    .management-bar {
        background: white;
        border: 1px solid #e0f2fe;
        border-radius: 14px;
        padding: 16px 20px;
        margin: 1rem 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 10px rgba(3, 105, 161, 0.06);
    }
    
    .count-badge {
        background: linear-gradient(135deg, #0284c7, #0ea5e9);
        color: white;
        padding: 8px 20px;
        border-radius: 24px;
        font-weight: 600;
        font-size: 0.9rem;
        box-shadow: 0 4px 15px rgba(14, 165, 233, 0.25);
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    .count-number {
        font-size: 1.2rem;
        font-weight: 700;
    }
    
    /* 页脚 */
    .modern-footer {
        background: linear-gradient(135deg, #0369a1 0%, #0284c7 100%);
        border-radius: 16px;
        padding: 24px;
        margin-top: 2rem;
        text-align: center;
        color: white;
    }
    
    .footer-brand {
        font-size: 1.1rem;
        font-weight: 700;
        margin-bottom: 6px;
    }
    
    .footer-company {
        font-size: 0.9rem;
        opacity: 0.9;
        margin-bottom: 10px;
    }
    
    .footer-tags {
        display: flex;
        justify-content: center;
        gap: 10px;
        margin-top: 12px;
    }
    
    .footer-tag {
        background: rgba(255, 255, 255, 0.2);
        padding: 5px 14px;
        border-radius: 16px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    /* 分割线 */
    hr {
        border: none;
        height: 1px;
        background: #e2e8f0;
        margin: 1.5rem 0;
    }
    
    /* 标签颜色 */
    [data-testid="stMarkdownContainer"] p,
    label {
        color: #334155 !important;
    }
    
    /* 强制覆盖所有深色背景 */
    [data-baseweb] {
        background-color: white !important;
    }
    
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"] > div,
    [data-baseweb="input-container"] {
        background-color: white !important;
        background: white !important;
    }
    
    /* 数字输入框容器 */
    .stNumberInput > div,
    .stNumberInput > div > div {
        background: white !important;
        background-color: white !important;
    }
    
    /* 时间选择器容器 */  
    .stTimeInput > div,
    .stTimeInput > div > div,
    .stTimeInput [data-baseweb] {
        background: white !important;
        background-color: white !important;
    }
    
    /* 日期选择器 */
    .stDateInput > div,
    .stDateInput > div > div,
    .stDateInput [data-baseweb] {
        background: white !important;
        background-color: white !important;
    }
    
    /* 所有选择框下拉菜单 */
    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [data-baseweb="list"],
    [role="listbox"] {
        background: white !important;
        background-color: white !important;
    }
    
    /* 按钮里的图标 */
    .stNumberInput button {
        background: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
    }
    
    .stNumberInput button:hover {
        background: #e2e8f0 !important;
    }
    
    /* ========== 日期选择器彻底修复 ========== */
    [data-baseweb="calendar"],
    [data-baseweb="datepicker"],
    [data-baseweb="calendar"] *,
    [data-baseweb="datepicker"] * {
        background: white !important;
        background-color: white !important;
    }
    
    /* 日期选择器头部 */
    [data-baseweb="calendar"] > div:first-child,
    [data-baseweb="calendar"] button {
        background: white !important;
        background-color: white !important;
        color: #1e293b !important;
    }
    
    /* 月份/年份选择 */
    [data-baseweb="calendar"] [data-baseweb="select"],
    [data-baseweb="calendar"] [data-baseweb="select"] > div {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* 日期格子 */
    [data-baseweb="calendar"] [role="gridcell"],
    [data-baseweb="calendar"] [role="gridcell"] > div {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* 选中的日期 */
    [data-baseweb="calendar"] [aria-selected="true"],
    [data-baseweb="calendar"] [aria-selected="true"] > div {
        background: #0ea5e9 !important;
        color: white !important;
    }
    
    /* 今天的日期 */
    [data-baseweb="calendar"] [data-today="true"] {
        border: 2px solid #0ea5e9 !important;
    }
    
    /* 星期标题 */
    [data-baseweb="calendar"] [role="columnheader"] {
        color: #64748b !important;
    }
    
    /* ========== 多选框/下拉框彻底修复 ========== */
    [data-baseweb="popover"] > div,
    [data-baseweb="popover"] > div > div,
    [data-baseweb="popover"] ul,
    [data-baseweb="popover"] li {
        background: white !important;
        background-color: white !important;
        color: #1e293b !important;
    }
    
    /* 下拉选项悬停 */
    [data-baseweb="popover"] li:hover,
    [data-baseweb="menu"] li:hover,
    [role="option"]:hover {
        background: #f0f9ff !important;
        background-color: #f0f9ff !important;
    }
    
    /* 多选框标签 */
    [data-baseweb="tag"] {
        background: #e0f2fe !important;
        color: #0369a1 !important;
    }
    
    /* ========== 弹出层容器 ========== */
    div[data-floating-ui-portal] > div,
    div[data-floating-ui-portal] > div > div {
        background: white !important;
        background-color: white !important;
    }
    
    /* ========== 时间选择器 ========== */
    [data-baseweb="time-picker"],
    [data-baseweb="time-picker"] * {
        background: white !important;
        background-color: white !important;
        color: #1e293b !important;
    }
    
    /* ========== 侧边栏特殊修复 ========== */
    [data-testid="stSidebar"] [data-baseweb="calendar"],
    [data-testid="stSidebar"] [data-baseweb="popover"],
    [data-testid="stSidebar"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-baseweb="input"],
    [data-testid="stSidebar"] div[data-baseweb] {
        background: white !important;
        background-color: white !important;
    }
    
    /* 侧边栏日期输入框 */
    [data-testid="stSidebar"] .stDateInput > div > div,
    [data-testid="stSidebar"] .stDateInput input {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* 侧边栏多选框 */
    [data-testid="stSidebar"] .stMultiSelect > div > div,
    [data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] {
        background: #e0f2fe !important;
        color: #0369a1 !important;
    }
    
    [data-testid="stSidebar"] .stMultiSelect > div > div > div:first-child {
        background: white !important;
    }
    
    /* ========== 全局弹出层终极修复 ========== */
    body [data-baseweb="popover"],
    body [data-baseweb="menu"],
    body [data-baseweb="calendar"],
    body [data-baseweb="select"] ul,
    body [data-baseweb="select"] li,
    body div[role="listbox"],
    body ul[role="listbox"],
    body ul[role="listbox"] li,
    body [data-floating-ui-portal],
    body [data-floating-ui-portal] > div {
        background: white !important;
        background-color: white !important;
    }
    
    /* 确保所有弹出层文字颜色 */
    body [data-baseweb="popover"] *,
    body [data-baseweb="menu"] *,
    body [data-baseweb="calendar"] *,
    body div[role="listbox"] *,
    body ul[role="listbox"] * {
        color: #1e293b !important;
    }
    
    /* 日历选中日期的蓝色保持 */
    body [aria-selected="true"],
    body [aria-selected="true"] div {
        background: #0ea5e9 !important;
        color: white !important;
    }
    
</style>

<script>
// 日期控件中文本地化
const monthNamesCN = {
    'January': '一月', 'February': '二月', 'March': '三月', 'April': '四月',
    'May': '五月', 'June': '六月', 'July': '七月', 'August': '八月',
    'September': '九月', 'October': '十月', 'November': '十一月', 'December': '十二月'
};
const dayNamesCN = {'Mo': '一', 'Tu': '二', 'We': '三', 'Th': '四', 'Fr': '五', 'Sa': '六', 'Su': '日'};

function translateDatePickerCN() {
    document.querySelectorAll('[data-baseweb="popover"] li, [role="option"], [data-baseweb="calendar"] [data-baseweb="select"] div, [data-baseweb="calendar"] button').forEach(el => {
        const text = el.textContent.trim();
        if (monthNamesCN[text]) el.textContent = monthNamesCN[text];
    });
    document.querySelectorAll('[role="columnheader"]').forEach(el => {
        const text = el.textContent.trim();
        if (dayNamesCN[text]) el.textContent = dayNamesCN[text];
    });
}
new MutationObserver(translateDatePickerCN).observe(document.body, {childList: true, subtree: true});
setInterval(translateDatePickerCN, 300);

// 强制展开侧边栏 - 清除LocalStorage中的收起状态
function forceExpandSidebar() {
    // 清除Streamlit保存的侧边栏状态
    try {
        const keys = Object.keys(localStorage);
        keys.forEach(key => {
            if (key.includes('sidebar') || key.includes('Sidebar')) {
                localStorage.removeItem(key);
            }
        });
    } catch(e) {}
    
    // 确保侧边栏显示
    const sidebar = document.querySelector('[data-testid="stSidebar"]');
    if (sidebar) {
        sidebar.style.transform = 'none';
        sidebar.style.width = '21rem';
        sidebar.style.left = '0';
        sidebar.setAttribute('aria-expanded', 'true');
    }
}

// 页面加载时执行
setTimeout(forceExpandSidebar, 100);
setTimeout(forceExpandSidebar, 500);
setTimeout(forceExpandSidebar, 1000);

// 持续确保侧边栏展开
setInterval(forceExpandSidebar, 1000);
</script>
""", unsafe_allow_html=True)

# 头部横幅 - 现代玻璃态设计
st.markdown('''
<div class="glass-header">
    <div class="header-content">
        <div class="logo-container">💧</div>
        <div class="title-area">
            <div class="company-title">广州市增城自来水有限公司</div>
            <div class="system-name">供水抢修工程工单系统</div>
            <div class="header-badge">✨ 智能填表 · 高效办公</div>
        </div>
    </div>
</div>
''', unsafe_allow_html=True)

# 侧边栏 - 现代化设计
with st.sidebar:
    # 用户信息和登出按钮
    st.markdown(f'''
    <div style="background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 100%); 
                border-radius: 14px; padding: 16px; margin-bottom: 20px;
                box-shadow: 0 4px 15px rgba(3, 105, 161, 0.2);">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="width: 45px; height: 45px; background: rgba(255,255,255,0.2);
                        border-radius: 12px; display: flex; align-items: center;
                        justify-content: center; font-size: 22px;">👤</div>
            <div>
                <div style="color: white; font-weight: 600; font-size: 1rem;">
                    {st.session_state.user_name}
                </div>
                <div style="color: rgba(255,255,255,0.8); font-size: 0.8rem;">
                    @{st.session_state.username}
                </div>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # 登出按钮
    if st.button("🚪 退出登录", use_container_width=True, key="logout_btn"):
        logout()
    
    st.markdown("---")
    
    st.markdown('''
    <div class="sidebar-section">
        <div class="sidebar-label">⚙️ 基础设置</div>
    </div>
    ''', unsafe_allow_html=True)
    
    # 工程编号生成
    today = date.today()
    
    project_date = st.date_input("📅 施工日期", value=today)
    
    # 根据日期自动生成工程编号
    default_project_code = generate_project_code(project_date)
    project_code = st.text_input("🔢 工程编号", value=default_project_code)
    
    site_manager = st.text_input("👤 现场负责人", value="黄捷华")
    start_date = st.date_input("🚀 开工日期", value=today)
    
    st.markdown("---")
    st.markdown('''
    <div class="sidebar-section">
        <div class="sidebar-label">📋 管材选项</div>
    </div>
    ''', unsafe_allow_html=True)
    pipe_materials = st.multiselect(
        "选择管材类型",
        ["PVC", "钢塑", "镀锌", "钢管", "砼", "PE"],
        default=["PVC", "钢塑"]
    )
    
    st.markdown("---")
    st.markdown('''
    <div class="sidebar-section">
        <div class="sidebar-label">📂 输出设置</div>
    </div>
    ''', unsafe_allow_html=True)
    output_folder = st.text_input("输出文件夹", value="output")
    
    # 侧边栏底部信息
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 16px;">
        <div style="width: 50px; height: 50px; margin: 0 auto 10px; 
                    background: linear-gradient(135deg, #0284c7, #0ea5e9);
                    border-radius: 14px; display: flex; align-items: center; 
                    justify-content: center; font-size: 24px;
                    box-shadow: 0 4px 15px rgba(14, 165, 233, 0.25);">
            💧
        </div>
        <div style="color: #0369a1; font-weight: 600; font-size: 0.9rem;">Version 2.0</div>
        <div style="color: #64748b; font-size: 0.8rem; margin-top: 4px;">
            智能工单系统
        </div>
    </div>
    """, unsafe_allow_html=True)

# 主内容区
st.markdown('''
<div class="section-title">
    <div class="section-icon">📝</div>
    <span>工程信息录入</span>
</div>
''', unsafe_allow_html=True)

# 初始化session state
if 'projects' not in st.session_state:
    st.session_state.projects = []

if 'project_count' not in st.session_state:
    st.session_state.project_count = 1

# 添加工程按钮 - 简洁设计
st.markdown(f"""
<div class="management-bar">
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="font-size: 1.3rem;">📊</span>
        <span style="font-weight: 600; color: #0369a1; font-size: 1rem;">工程管理</span>
    </div>
    <div class="count-badge">
        <span>已添加</span>
        <span class="count-number">{st.session_state.project_count}</span>
        <span>个工程</span>
    </div>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("➕ 添加工程", use_container_width=True):
        st.session_state.project_count += 1
        st.rerun()
with col2:
    if st.button("➖ 删除最后一个", use_container_width=True) and st.session_state.project_count > 1:
        st.session_state.project_count -= 1
        st.rerun()

st.markdown("")  # 间距

# 工程信息输入区
projects_data = []

for i in range(st.session_state.project_count):
    with st.expander(f"🔹 工程 {i+1} {'📍' if i == 0 else ''}", expanded=(i == 0)):
        col1, col2 = st.columns(2)
        
        with col1:
            project_name = st.text_input(
                "工程名称",
                value=f"",
                key=f"name_{i}",
                placeholder="例：沙庄土江北路de32管维修"
            )
            location = st.text_input(
                "施工地点",
                value="",
                key=f"location_{i}",
                placeholder="例：沙庄土江北路"
            )
            diameter = st.text_input(
                "管径(mm)",
                value="",
                key=f"diameter_{i}",
                placeholder="例：de25、de32、DN50"
            )
        
        with col2:
            construction_date = st.date_input(
                "施工日期",
                value=today,
                key=f"construction_date_{i}"
            )
            material = st.selectbox(
                "管材",
                ["PVC", "钢塑", "镀锌", "钢管", "砼", "PE"],
                key=f"material_{i}"
            )
            water_loss = st.number_input(
                "水损(吨)",
                min_value=0,
                value=0,
                key=f"water_loss_{i}"
            )
        
        st.markdown("##### 施工情况描述")
        construction_desc = st.text_area(
            "供水服务部自行组织施工情况",
            value="",
            key=f"desc_{i}",
            placeholder="例：安装H25哈夫节1个。",
            height=80
        )
        
        # 材料使用
        st.markdown("##### 使用材料")
        
        # 初始化材料数量
        if f'material_count_{i}' not in st.session_state:
            st.session_state[f'material_count_{i}'] = 1
        
        mat_btn_col1, mat_btn_col2, mat_btn_col3 = st.columns([1, 1, 6])
        with mat_btn_col1:
            if st.button("➕ 添加材料", key=f"add_mat_{i}", use_container_width=True):
                st.session_state[f'material_count_{i}'] += 1
                st.rerun()
        with mat_btn_col2:
            if st.button("➖ 删除材料", key=f"del_mat_{i}", use_container_width=True) and st.session_state[f'material_count_{i}'] > 1:
                st.session_state[f'material_count_{i}'] -= 1
                st.rerun()
        
        materials_list = []
        for m in range(st.session_state[f'material_count_{i}']):
            mat_col1, mat_col2, mat_col3, mat_col4 = st.columns(4)
            with mat_col1:
                mat_name = st.text_input(f"材料名称 {m+1}", key=f"mat_name_{i}_{m}", placeholder="哈夫节")
            with mat_col2:
                mat_model = st.text_input(f"型号 {m+1}", key=f"mat_model_{i}_{m}", placeholder="H25")
            with mat_col3:
                mat_qty = st.number_input(f"数量 {m+1}", min_value=0, value=1, key=f"mat_qty_{i}_{m}")
            with mat_col4:
                mat_unit = st.selectbox(f"单位 {m+1}", ["个", "米", "套", "根"], key=f"mat_unit_{i}_{m}")
            
            if mat_name:
                materials_list.append({
                    "name": mat_name,
                    "model": mat_model,
                    "quantity": mat_qty,
                    "unit": mat_unit
                })
        
        # 安全工作
        st.markdown("##### 安全工作")
        safety_col1, safety_col2, safety_col3, safety_col4 = st.columns(4)
        with safety_col1:
            full_enclosure = st.checkbox("全密扣围闭", value=True, key=f"enclosure_{i}")
        with safety_col2:
            safety_helmet = st.checkbox("佩戴安全帽", value=True, key=f"helmet_{i}")
        with safety_col3:
            safety_light = st.checkbox("安全指示灯", value=True, key=f"light_{i}")
        with safety_col4:
            work_support = st.checkbox("工作位支护", value=True, key=f"support_{i}")
        
        # 安装公司设备
        st.markdown("##### 安装公司 - 设备")
        if f'equip_count_{i}' not in st.session_state:
            st.session_state[f'equip_count_{i}'] = 1
        
        equip_btn_col1, equip_btn_col2, equip_btn_col3 = st.columns([1, 1, 6])
        with equip_btn_col1:
            if st.button("➕ 添加设备", key=f"add_equip_{i}", use_container_width=True):
                st.session_state[f'equip_count_{i}'] += 1
                st.rerun()
        with equip_btn_col2:
            if st.button("➖ 删除设备", key=f"del_equip_{i}", use_container_width=True) and st.session_state[f'equip_count_{i}'] > 1:
                st.session_state[f'equip_count_{i}'] -= 1
                st.rerun()
        
        equipment_list = []
        for e in range(st.session_state[f'equip_count_{i}']):
            eq_col1, eq_col2, eq_col3, eq_col4, eq_col5 = st.columns(5)
            with eq_col1:
                eq_name = st.text_input(f"设备名称 {e+1}", key=f"eq_name_{i}_{e}", placeholder="挖掘机")
            with eq_col2:
                eq_model = st.text_input(f"型号规格 {e+1}", key=f"eq_model_{i}_{e}", placeholder="小型")
            with eq_col3:
                eq_qty = st.number_input(f"数量 {e+1}", min_value=0, value=1, key=f"eq_qty_{i}_{e}")
            with eq_col4:
                eq_arrive = st.time_input(f"到场时间 {e+1}", value=time(8, 0), key=f"eq_arrive_{i}_{e}")
            with eq_col5:
                eq_leave = st.time_input(f"退场时间 {e+1}", value=time(18, 0), key=f"eq_leave_{i}_{e}")
            
            if eq_name:
                equipment_list.append({
                    "name": eq_name,
                    "model": eq_model,
                    "quantity": eq_qty,
                    "arrive_time": eq_arrive,
                    "leave_time": eq_leave
                })
        
        # 安装公司签证人工
        st.markdown("##### 安装公司 - 签证人工")
        install_labor_col1, install_labor_col2, install_labor_col3 = st.columns(3)
        with install_labor_col1:
            install_labor_type = st.text_input("工种", key=f"install_labor_type_{i}", placeholder="管道工")
        with install_labor_col2:
            install_labor_days = st.number_input("工日数", min_value=0.0, value=0.0, step=0.5, key=f"install_labor_days_{i}")
        with install_labor_col3:
            install_labor_note = st.text_input("备注", key=f"install_labor_note_{i}")
        
        # 分包单位（管道安装）签证人工
        st.markdown("##### 分包单位（管道安装）- 签证人工")
        pipe_labor_col1, pipe_labor_col2, pipe_labor_col3 = st.columns(3)
        with pipe_labor_col1:
            pipe_labor_type = st.text_input("工种", key=f"pipe_labor_type_{i}", placeholder="焊工")
        with pipe_labor_col2:
            pipe_labor_days = st.number_input("工日数", min_value=0.0, value=0.0, step=0.5, key=f"pipe_labor_days_{i}")
        with pipe_labor_col3:
            pipe_labor_note = st.text_input("备注", key=f"pipe_labor_note_{i}")
        
        # 分包单位（土石方）设备
        st.markdown("##### 分包单位（土石方）- 设备")
        if f'earth_equip_count_{i}' not in st.session_state:
            st.session_state[f'earth_equip_count_{i}'] = 1
        
        earth_eq_btn1, earth_eq_btn2, earth_eq_btn3 = st.columns([1, 1, 6])
        with earth_eq_btn1:
            if st.button("➕ 添加", key=f"add_earth_eq_{i}", use_container_width=True):
                st.session_state[f'earth_equip_count_{i}'] += 1
                st.rerun()
        with earth_eq_btn2:
            if st.button("➖ 删除", key=f"del_earth_eq_{i}", use_container_width=True) and st.session_state[f'earth_equip_count_{i}'] > 1:
                st.session_state[f'earth_equip_count_{i}'] -= 1
                st.rerun()
        
        earth_equipment_list = []
        for ee in range(st.session_state[f'earth_equip_count_{i}']):
            ee_col1, ee_col2, ee_col3, ee_col4, ee_col5 = st.columns(5)
            with ee_col1:
                ee_name = st.text_input(f"设备名称 {ee+1}", key=f"ee_name_{i}_{ee}", placeholder="挖掘机")
            with ee_col2:
                ee_model = st.text_input(f"型号规格 {ee+1}", key=f"ee_model_{i}_{ee}")
            with ee_col3:
                ee_qty = st.number_input(f"数量 {ee+1}", min_value=0, value=1, key=f"ee_qty_{i}_{ee}")
            with ee_col4:
                ee_arrive = st.time_input(f"到场 {ee+1}", value=time(8, 0), key=f"ee_arrive_{i}_{ee}")
            with ee_col5:
                ee_leave = st.time_input(f"退场 {ee+1}", value=time(18, 0), key=f"ee_leave_{i}_{ee}")
            
            if ee_name:
                earth_equipment_list.append({
                    "name": ee_name,
                    "model": ee_model,
                    "quantity": ee_qty,
                    "arrive_time": ee_arrive,
                    "leave_time": ee_leave
                })
        
        # 分包单位（土石方）材料
        st.markdown("##### 分包单位（土石方）- 材料")
        if f'earth_mat_count_{i}' not in st.session_state:
            st.session_state[f'earth_mat_count_{i}'] = 1
        
        earth_mat_btn1, earth_mat_btn2, earth_mat_btn3 = st.columns([1, 1, 6])
        with earth_mat_btn1:
            if st.button("➕ 材料", key=f"add_earth_mat_{i}", use_container_width=True):
                st.session_state[f'earth_mat_count_{i}'] += 1
                st.rerun()
        with earth_mat_btn2:
            if st.button("➖ 材料", key=f"del_earth_mat_{i}", use_container_width=True) and st.session_state[f'earth_mat_count_{i}'] > 1:
                st.session_state[f'earth_mat_count_{i}'] -= 1
                st.rerun()
        
        earth_materials_list = []
        for em in range(st.session_state[f'earth_mat_count_{i}']):
            em_col1, em_col2, em_col3, em_col4 = st.columns(4)
            with em_col1:
                em_name = st.text_input(f"材料名称 {em+1}", key=f"em_name_{i}_{em}")
            with em_col2:
                em_model = st.text_input(f"型号 {em+1}", key=f"em_model_{i}_{em}")
            with em_col3:
                em_qty = st.number_input(f"数量 {em+1}", min_value=0, value=0, key=f"em_qty_{i}_{em}")
            with em_col4:
                em_unit = st.selectbox(f"单位 {em+1}", ["个", "米", "套", "根", "吨", "m³"], key=f"em_unit_{i}_{em}")
            
            if em_name:
                earth_materials_list.append({
                    "name": em_name,
                    "model": em_model,
                    "quantity": em_qty,
                    "unit": em_unit
                })
        
        # 土石方情况
        st.markdown("##### 土石方情况")
        earth_col1, earth_col2, earth_col3, earth_col4 = st.columns(4)
        with earth_col1:
            earth_length = st.number_input("长(m)", min_value=0.0, value=0.0, step=0.1, key=f"earth_len_{i}")
        with earth_col2:
            earth_width = st.number_input("宽(m)", min_value=0.0, value=0.0, step=0.1, key=f"earth_wid_{i}")
        with earth_col3:
            earth_height = st.number_input("高(m)", min_value=0.0, value=0.0, step=0.1, key=f"earth_hei_{i}")
        with earth_col4:
            earth_total = earth_length * earth_width * earth_height
            st.metric("合计(m³)", f"{earth_total:.2f}")
        
        # 分包单位（土石方）签证人工
        st.markdown("##### 分包单位（土石方）- 签证人工")
        earth_labor_col1, earth_labor_col2, earth_labor_col3 = st.columns(3)
        with earth_labor_col1:
            earth_labor_type = st.text_input("工种", key=f"earth_labor_type_{i}", placeholder="挖掘机操作员")
        with earth_labor_col2:
            earth_labor_days = st.number_input("工日数", min_value=0.0, value=0.0, step=0.5, key=f"earth_labor_days_{i}")
        with earth_labor_col3:
            earth_labor_note = st.text_input("备注", key=f"earth_labor_note_{i}")
        
        # 时间节点
        st.markdown("##### 时间节点")
        time_col1, time_col2 = st.columns(2)
        with time_col1:
            valve_close_time = st.time_input("关阀时间", value=time(10, 0), key=f"valve_close_{i}")
            repair_complete_time = st.time_input("管道修复完成时间", value=time(11, 0), key=f"repair_complete_{i}")
        with time_col2:
            valve_open_time = st.time_input("开阀时间", value=time(11, 0), key=f"valve_open_{i}")
            restore_time = st.time_input("恢复正常供水时间", value=time(11, 0), key=f"restore_{i}")
        
        road_repair_time = st.time_input("道路等现场修复完成时间", value=time(11, 0), key=f"road_repair_{i}")
        
        # 收集数据
        projects_data.append({
            "index": i + 1,
            "project_name": project_name,
            "location": location,
            "diameter": diameter,
            "material": material,
            "water_loss": water_loss,
            "construction_date": construction_date,
            "construction_desc": construction_desc,
            "materials": materials_list,
            "equipment": equipment_list,
            "install_labor": {
                "type": install_labor_type,
                "days": install_labor_days,
                "note": install_labor_note
            },
            "pipe_labor": {
                "type": pipe_labor_type,
                "days": pipe_labor_days,
                "note": pipe_labor_note
            },
            "earth_equipment": earth_equipment_list,
            "earth_materials": earth_materials_list,
            "earthwork": {
                "length": earth_length,
                "width": earth_width,
                "height": earth_height,
                "total": earth_total
            },
            "earth_labor": {
                "type": earth_labor_type,
                "days": earth_labor_days,
                "note": earth_labor_note
            },
            "valve_close_time": valve_close_time,
            "repair_complete_time": repair_complete_time,
            "valve_open_time": valve_open_time,
            "restore_time": restore_time,
            "road_repair_time": road_repair_time,
            "safety": {
                "full_enclosure": full_enclosure,
                "safety_helmet": safety_helmet,
                "safety_light": safety_light,
                "work_support": work_support
            }
        })

st.markdown("---")

# 人员关联
st.markdown('''
<div class="section-title">
    <div class="section-icon">👥</div>
    <span>人员与单位</span>
</div>
''', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    involves_installation = st.radio(
        "是否涉及安装公司人员",
        ["否", "是"],
        horizontal=True
    )
    installation_desc = ""
    if involves_installation == "是":
        installation_desc = st.text_area("安装公司施工情况", height=80)
    
with col2:
    involves_subcontract = st.radio(
        "是否涉及分包单位",
        ["否", "是"],
        horizontal=True
    )

st.markdown("---")

# 生成文档
st.markdown('''
<div class="section-title">
    <div class="section-icon">📄</div>
    <span>生成文档</span>
</div>
''', unsafe_allow_html=True)

# 汇总显示 - 现代化版
valid_count = len([p for p in projects_data if p["project_name"]])
if valid_count > 0:
    st.markdown(f'''
    <div class="stats-row">
        <div class="stat-item">
            <div class="stat-value">{valid_count}</div>
            <div class="stat-label">已录入工程数</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{project_code.split("-")[-1][:8] if project_code else "N/A"}</div>
            <div class="stat-label">工程编号日期</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{site_manager}</div>
            <div class="stat-label">现场负责人</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown('<p style="color: #0369a1; font-weight: 600; margin: 16px 0 10px 0; font-size: 0.95rem;">📋 已录入的工程清单</p>', unsafe_allow_html=True)
    project_list_html = '<div class="project-list-modern">'
    for p in projects_data:
        if p["project_name"]:
            project_list_html += f'''
            <div class="project-item">
                <div class="project-number">{p['index']}</div>
                <div class="project-info">
                    <div class="project-name">{p['project_name']}</div>
                    <div class="project-meta">
                        <span>📍 {p['location']}</span>
                        <span>🔧 {p['diameter']} {p['material']}</span>
                    </div>
                </div>
            </div>
            '''
    project_list_html += '</div>'
    st.markdown(project_list_html, unsafe_allow_html=True)

st.markdown("")  # 添加间距
col1, col2, col3 = st.columns([2, 2, 4])
with col1:
    generate_btn = st.button("🚀 生成并预览文档", type="primary", use_container_width=True)
with col2:
    preview_data_btn = st.button("👁️ 预览表单数据", use_container_width=True)

if generate_btn:
    # 验证数据
    valid_projects = [p for p in projects_data if p["project_name"]]
    
    if not valid_projects:
        st.error("❌ 请至少填写一个工程名称！")
    else:
        with st.spinner("正在生成文档..."):
            try:
                # 准备数据
                form_data = {
                    "project_code": project_code,
                    "project_date": project_date,
                    "site_manager": site_manager,
                    "start_date": start_date,
                    "pipe_materials": "、".join(pipe_materials),
                    "involves_installation": involves_installation == "是",
                    "installation_desc": installation_desc,
                    "involves_subcontract": involves_subcontract == "是",
                    "projects": valid_projects
                }
                
                # 生成文档
                output_path = os.path.join(os.path.dirname(__file__), output_folder)
                result = generate_all_documents(form_data, output_path)
                
                if result["success"]:
                    st.success(f"✅ 文档生成成功！共生成 {len(result['files'])} 个文件")
                    st.info(f"📂 文件保存位置：`{output_path}`")
                    
                    # 保存到数据库
                    if DB_AVAILABLE:
                        try:
                            # 准备数据库保存数据
                            db_data = {
                                "project_code": project_code,
                                "construction_date": project_date,
                                "start_date": start_date,
                                "site_manager": site_manager,
                                "pipe_materials": pipe_materials,
                                "involves_install_company": involves_installation == "是",
                                "involves_subcontractor": involves_subcontract == "是",
                                "install_company_situation": installation_desc,
                                "output_folder": output_folder,
                                "created_by": st.session_state.get("username", "admin"),
                                "projects": []
                            }
                            
                            # 添加工程项目数据
                            for proj in valid_projects:
                                proj_data = {
                                    "name": proj.get("project_name", ""),
                                    "location": proj.get("location", ""),
                                    "diameter": proj.get("diameter", ""),
                                    "pipe_material": proj.get("pipe_material", ""),
                                    "water_loss": proj.get("water_loss", 0),
                                    "construction_date": proj.get("construction_date", project_date),
                                    "construction_description": proj.get("construction_desc", ""),
                                    
                                    # 安全工作
                                    "safety_enclosure": proj.get("safety_enclosure", True),
                                    "safety_helmet": proj.get("safety_helmet", True),
                                    "safety_light": proj.get("safety_light", True),
                                    "safety_support": proj.get("safety_support", True),
                                    
                                    # 安装公司签证人工
                                    "install_labor_type": proj.get("install_labor_type", ""),
                                    "install_labor_days": proj.get("install_labor_days", 0),
                                    "install_labor_remark": proj.get("install_labor_remark", ""),
                                    
                                    # 分包单位（管道安装）签证人工
                                    "sub_pipe_labor_type": proj.get("sub_pipe_labor_type", ""),
                                    "sub_pipe_labor_days": proj.get("sub_pipe_labor_days", 0),
                                    "sub_pipe_labor_remark": proj.get("sub_pipe_labor_remark", ""),
                                    
                                    # 土石方情况
                                    "earthwork_length": proj.get("earthwork_length", 0),
                                    "earthwork_width": proj.get("earthwork_width", 0),
                                    "earthwork_height": proj.get("earthwork_height", 0),
                                    "earthwork_total": proj.get("earthwork_total", 0),
                                    
                                    # 分包单位（土石方）签证人工
                                    "sub_earth_labor_type": proj.get("sub_earth_labor_type", ""),
                                    "sub_earth_labor_days": proj.get("sub_earth_labor_days", 0),
                                    "sub_earth_labor_remark": proj.get("sub_earth_labor_remark", ""),
                                    
                                    # 时间节点
                                    "valve_close_time": proj.get("valve_close_time"),
                                    "pipe_repair_time": proj.get("pipe_repair_time"),
                                    "valve_open_time": proj.get("valve_open_time"),
                                    "water_restore_time": proj.get("water_restore_time"),
                                    "road_repair_time": proj.get("road_repair_time"),
                                    
                                    # 材料
                                    "materials": proj.get("materials", []),
                                    
                                    # 设备
                                    "install_equipment": proj.get("install_equipment", []),
                                    "sub_earth_equipment": proj.get("sub_earth_equipment", []),
                                    "sub_earth_materials": proj.get("sub_earth_materials", []),
                                }
                                db_data["projects"].append(proj_data)
                            
                            # 保存到数据库
                            db_result = save_work_order(db_data)
                            if db_result.get("success"):
                                st.success(f"💾 数据已保存到数据库！")
                            else:
                                st.warning(f"⚠️ 数据库保存失败：{db_result.get('error', '未知错误')}")
                        except Exception as db_err:
                            st.warning(f"⚠️ 数据库保存出错：{str(db_err)}")
                    
                    # 创建ZIP文件
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                        for f in result["files"]:
                            file_path = os.path.join(output_path, f)
                            zip_file.write(file_path, f)
                    zip_buffer.seek(0)
                    
                    # ZIP文件名使用工程编号
                    zip_filename = f"{project_code.replace('/', '-')}.zip"
                    
                    # 提供下载按钮
                    st.markdown("**📥 下载文件：**")
                    
                    # 一键下载所有文件
                    col_zip, col_space = st.columns([2, 6])
                    with col_zip:
                        st.download_button(
                            label="📦 一键下载全部文件 (ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name=zip_filename,
                            mime="application/zip",
                            use_container_width=True,
                            type="primary"
                        )
                    
                    # 单独下载每个文件
                    st.markdown("或单独下载：")
                    download_cols = st.columns(len(result["files"]))
                    for idx, f in enumerate(result["files"]):
                        file_path = os.path.join(output_path, f)
                        with open(file_path, "rb") as fp:
                            download_cols[idx].download_button(
                                label=f"📄 {f[:20]}...",
                                data=fp.read(),
                                file_name=f,
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True
                            )
                    
                    # 生成预览HTML
                    st.markdown("---")
                    st.markdown("### 📋 文档预览（包含附件2、附件6、附件7全部内容）")
                    
                    # 预览所有附件
                    preview_html = generate_preview_html(form_data, valid_projects)
                    
                    # 根据工程数量动态调整高度
                    preview_height = 1000 + len(valid_projects) * 1500
                    
                    # 显示预览和打印按钮
                    components.html(preview_html, height=preview_height, scrolling=True)
                    
                else:
                    st.error(f"❌ 生成失败：{result['error']}")
                    
            except Exception as e:
                st.error(f"❌ 发生错误：{str(e)}")
                import traceback
                st.code(traceback.format_exc())

# 预览表单数据功能
if preview_data_btn:
    st.markdown("### 📊 表单数据预览")
    valid_projects = [p for p in projects_data if p["project_name"]]
    preview_data = {
        "工程编号": project_code,
        "日期": str(project_date),
        "现场负责人": site_manager,
        "开工日期": str(start_date),
        "管材类型": pipe_materials,
        "工程数量": len(valid_projects),
        "工程详情": valid_projects
    }
    st.json(preview_data)

# 页脚 - 现代化设计
st.markdown("""
<div class="modern-footer">
    <div class="footer-brand">💧 供水抢修工程工单系统 v2.0</div>
    <div class="footer-company">广州市增城自来水有限公司 © 2025</div>
    <div class="footer-tags">
        <span class="footer-tag">⚡ 高效</span>
        <span class="footer-tag">🤖 智能</span>
        <span class="footer-tag">✨ 便捷</span>
    </div>
</div>
""", unsafe_allow_html=True)

