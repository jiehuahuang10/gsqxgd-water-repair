# -*- coding: utf-8 -*-
"""
Supabase 配置文件
支持本地开发和 Streamlit Cloud 部署
"""

import os

# 尝试从 Streamlit Secrets 获取配置（云端部署）
try:
    import streamlit as st
    SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
    SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
    SUPABASE_ANON_KEY = st.secrets.get("SUPABASE_ANON_KEY", "")
except:
    # 本地开发：从环境变量或默认值获取
    SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://pocarkarlxhkoeqruuob.supabase.co")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "sb_secret_FosC_aPVAxhqpZPPnOVSug_CmlBWOE2")
    SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "sb_publishable_6jzfhMO5lT-3wgfij8WkQg_nQSL9fvI")

# 数据库表名
TABLE_WORK_ORDERS = "work_orders"  # 工单主表
TABLE_PROJECTS = "projects"  # 工程项目表
TABLE_MATERIALS = "materials"  # 材料表
TABLE_EQUIPMENT = "equipment"  # 设备表
TABLE_LABOR = "labor"  # 人工表

