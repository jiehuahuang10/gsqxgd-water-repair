# -*- coding: utf-8 -*-
"""
数据库操作模块 - Supabase 集成
"""

from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY, TABLE_WORK_ORDERS, TABLE_PROJECTS, TABLE_MATERIALS, TABLE_EQUIPMENT
from datetime import datetime, date, time
import uuid

# 创建 Supabase 客户端
supabase: Client = None

def init_supabase():
    """初始化 Supabase 客户端"""
    global supabase
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        return True
    except Exception as e:
        print(f"Supabase 连接失败: {e}")
        return False

def get_supabase():
    """获取 Supabase 客户端"""
    global supabase
    if supabase is None:
        init_supabase()
    return supabase

def convert_time_to_str(t):
    """将 time 对象转换为字符串"""
    if isinstance(t, time):
        return t.strftime("%H:%M:%S")
    return t

def convert_date_to_str(d):
    """将 date 对象转换为字符串"""
    if isinstance(d, (date, datetime)):
        return d.strftime("%Y-%m-%d")
    return d

# ==================== 工单操作 ====================

def save_work_order(work_order_data: dict) -> dict:
    """
    保存工单数据到数据库
    
    Args:
        work_order_data: 工单数据字典，包含所有表单信息
    
    Returns:
        保存结果
    """
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "数据库连接失败"}
    
    try:
        # 1. 保存工单主表
        work_order = {
            "project_code": work_order_data.get("project_code", ""),
            "construction_date": convert_date_to_str(work_order_data.get("construction_date")),
            "start_date": convert_date_to_str(work_order_data.get("start_date")),
            "site_manager": work_order_data.get("site_manager", ""),
            "pipe_materials": work_order_data.get("pipe_materials", []),
            "involves_install_company": work_order_data.get("involves_install_company", False),
            "involves_subcontractor": work_order_data.get("involves_subcontractor", False),
            "install_company_situation": work_order_data.get("install_company_situation", ""),
            "output_folder": work_order_data.get("output_folder", "output"),
            "created_by": work_order_data.get("created_by", "admin"),
        }
        
        result = db.table(TABLE_WORK_ORDERS).insert(work_order).execute()
        
        if not result.data:
            return {"success": False, "error": "保存工单失败"}
        
        work_order_id = result.data[0]["id"]
        
        # 2. 保存工程项目
        projects = work_order_data.get("projects", [])
        for idx, project in enumerate(projects):
            project_data = {
                "work_order_id": work_order_id,
                "project_index": idx + 1,
                "project_name": project.get("name", ""),
                "location": project.get("location", ""),
                "diameter": project.get("diameter", ""),
                "pipe_material": project.get("pipe_material", ""),
                "water_loss": project.get("water_loss", 0),
                "construction_date": convert_date_to_str(project.get("construction_date")),
                "construction_description": project.get("construction_description", ""),
                
                # 安全工作
                "safety_enclosure": project.get("safety_enclosure", True),
                "safety_helmet": project.get("safety_helmet", True),
                "safety_light": project.get("safety_light", True),
                "safety_support": project.get("safety_support", True),
                
                # 安装公司签证人工
                "install_labor_type": project.get("install_labor_type", ""),
                "install_labor_days": project.get("install_labor_days", 0),
                "install_labor_remark": project.get("install_labor_remark", ""),
                
                # 分包单位（管道安装）签证人工
                "sub_pipe_labor_type": project.get("sub_pipe_labor_type", ""),
                "sub_pipe_labor_days": project.get("sub_pipe_labor_days", 0),
                "sub_pipe_labor_remark": project.get("sub_pipe_labor_remark", ""),
                
                # 土石方情况
                "earthwork_length": project.get("earthwork_length", 0),
                "earthwork_width": project.get("earthwork_width", 0),
                "earthwork_height": project.get("earthwork_height", 0),
                "earthwork_total": project.get("earthwork_total", 0),
                
                # 分包单位（土石方）签证人工
                "sub_earth_labor_type": project.get("sub_earth_labor_type", ""),
                "sub_earth_labor_days": project.get("sub_earth_labor_days", 0),
                "sub_earth_labor_remark": project.get("sub_earth_labor_remark", ""),
                
                # 时间节点
                "valve_close_time": convert_time_to_str(project.get("valve_close_time")),
                "pipe_repair_time": convert_time_to_str(project.get("pipe_repair_time")),
                "valve_open_time": convert_time_to_str(project.get("valve_open_time")),
                "water_restore_time": convert_time_to_str(project.get("water_restore_time")),
                "road_repair_time": convert_time_to_str(project.get("road_repair_time")),
            }
            
            proj_result = db.table(TABLE_PROJECTS).insert(project_data).execute()
            
            if proj_result.data:
                project_id = proj_result.data[0]["id"]
                
                # 3. 保存材料
                materials = project.get("materials", [])
                for mat_idx, material in enumerate(materials):
                    material_data = {
                        "project_id": project_id,
                        "material_type": "project",
                        "material_index": mat_idx + 1,
                        "material_name": material.get("name", ""),
                        "model": material.get("model", ""),
                        "quantity": material.get("quantity", 1),
                        "unit": material.get("unit", "个"),
                    }
                    db.table(TABLE_MATERIALS).insert(material_data).execute()
                
                # 保存分包土石方材料
                sub_materials = project.get("sub_earth_materials", [])
                for mat_idx, material in enumerate(sub_materials):
                    material_data = {
                        "project_id": project_id,
                        "material_type": "sub_earth",
                        "material_index": mat_idx + 1,
                        "material_name": material.get("name", ""),
                        "model": material.get("model", ""),
                        "quantity": material.get("quantity", 0),
                        "unit": material.get("unit", "个"),
                    }
                    db.table(TABLE_MATERIALS).insert(material_data).execute()
                
                # 4. 保存设备 - 安装公司设备
                install_equipment = project.get("install_equipment", [])
                for eq_idx, eq in enumerate(install_equipment):
                    eq_data = {
                        "project_id": project_id,
                        "equipment_type": "install",
                        "equipment_index": eq_idx + 1,
                        "equipment_name": eq.get("name", ""),
                        "model": eq.get("model", ""),
                        "quantity": eq.get("quantity", 1),
                        "arrival_time": convert_time_to_str(eq.get("arrival_time")),
                        "departure_time": convert_time_to_str(eq.get("departure_time")),
                    }
                    db.table(TABLE_EQUIPMENT).insert(eq_data).execute()
                
                # 保存分包土石方设备
                sub_equipment = project.get("sub_earth_equipment", [])
                for eq_idx, eq in enumerate(sub_equipment):
                    eq_data = {
                        "project_id": project_id,
                        "equipment_type": "sub_earth",
                        "equipment_index": eq_idx + 1,
                        "equipment_name": eq.get("name", ""),
                        "model": eq.get("model", ""),
                        "quantity": eq.get("quantity", 1),
                        "arrival_time": convert_time_to_str(eq.get("arrival_time")),
                        "departure_time": convert_time_to_str(eq.get("departure_time")),
                    }
                    db.table(TABLE_EQUIPMENT).insert(eq_data).execute()
        
        return {
            "success": True, 
            "work_order_id": work_order_id,
            "message": f"工单保存成功，共保存 {len(projects)} 个工程项目"
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_work_orders(limit: int = 50, offset: int = 0) -> dict:
    """
    获取工单列表
    
    Args:
        limit: 每页数量
        offset: 偏移量
    
    Returns:
        工单列表
    """
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "数据库连接失败", "data": []}
    
    try:
        result = db.table(TABLE_WORK_ORDERS)\
            .select("*")\
            .order("created_at", desc=True)\
            .range(offset, offset + limit - 1)\
            .execute()
        
        return {
            "success": True,
            "data": result.data,
            "count": len(result.data)
        }
    except Exception as e:
        return {"success": False, "error": str(e), "data": []}


def get_work_order_detail(work_order_id: str) -> dict:
    """
    获取工单详情，包含所有关联数据
    
    Args:
        work_order_id: 工单ID
    
    Returns:
        工单详情
    """
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "数据库连接失败"}
    
    try:
        # 获取工单主表
        work_order = db.table(TABLE_WORK_ORDERS)\
            .select("*")\
            .eq("id", work_order_id)\
            .single()\
            .execute()
        
        if not work_order.data:
            return {"success": False, "error": "工单不存在"}
        
        # 获取工程项目
        projects = db.table(TABLE_PROJECTS)\
            .select("*")\
            .eq("work_order_id", work_order_id)\
            .order("project_index")\
            .execute()
        
        # 为每个项目获取材料和设备
        projects_data = []
        for proj in projects.data:
            proj_id = proj["id"]
            
            # 获取材料
            materials = db.table(TABLE_MATERIALS)\
                .select("*")\
                .eq("project_id", proj_id)\
                .order("material_index")\
                .execute()
            
            # 获取设备
            equipment = db.table(TABLE_EQUIPMENT)\
                .select("*")\
                .eq("project_id", proj_id)\
                .order("equipment_index")\
                .execute()
            
            proj["materials"] = materials.data
            proj["equipment"] = equipment.data
            projects_data.append(proj)
        
        return {
            "success": True,
            "work_order": work_order.data,
            "projects": projects_data
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def delete_work_order(work_order_id: str) -> dict:
    """
    删除工单（级联删除所有关联数据）
    
    Args:
        work_order_id: 工单ID
    
    Returns:
        删除结果
    """
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "数据库连接失败"}
    
    try:
        result = db.table(TABLE_WORK_ORDERS)\
            .delete()\
            .eq("id", work_order_id)\
            .execute()
        
        return {"success": True, "message": "工单已删除"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_work_orders(keyword: str = "", start_date: str = None, end_date: str = None) -> dict:
    """
    搜索工单
    
    Args:
        keyword: 搜索关键词（工程编号）
        start_date: 开始日期
        end_date: 结束日期
    
    Returns:
        搜索结果
    """
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "数据库连接失败", "data": []}
    
    try:
        query = db.table(TABLE_WORK_ORDERS).select("*")
        
        if keyword:
            query = query.ilike("project_code", f"%{keyword}%")
        
        if start_date:
            query = query.gte("construction_date", start_date)
        
        if end_date:
            query = query.lte("construction_date", end_date)
        
        result = query.order("created_at", desc=True).execute()
        
        return {
            "success": True,
            "data": result.data,
            "count": len(result.data)
        }
    except Exception as e:
        return {"success": False, "error": str(e), "data": []}


# 测试连接
def test_connection() -> dict:
    """测试数据库连接"""
    db = get_supabase()
    if db is None:
        return {"success": False, "error": "无法创建数据库客户端"}
    
    try:
        # 尝试查询工单表
        result = db.table(TABLE_WORK_ORDERS).select("id").limit(1).execute()
        return {"success": True, "message": "数据库连接成功"}
    except Exception as e:
        error_msg = str(e)
        if "does not exist" in error_msg:
            return {"success": False, "error": "数据表不存在，请先创建数据表", "need_init": True}
        return {"success": False, "error": error_msg}

