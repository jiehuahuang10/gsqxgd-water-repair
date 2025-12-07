# -*- coding: utf-8 -*-
"""
Word文档生成器
自动填充施工工单、签证记录表、施工图片模板
"""
import os
import copy
from datetime import datetime, date, time
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# 模板文件路径
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")
TEMPLATE_WORK_ORDER = os.path.join(TEMPLATE_DIR, "附件2--广州市增城自来水有限公司施工工单.docx")
TEMPLATE_SIGN_RECORD = os.path.join(TEMPLATE_DIR, "附件6.1--爆漏抢修施工情况及签证记录表.docx")
TEMPLATE_PHOTOS = os.path.join(TEMPLATE_DIR, "附件7--施工图片.doc")


def set_cell_text(cell, text, font_name="宋体", font_size=10.5, bold=False, center=True):
    """设置单元格文本，默认居中对齐"""
    cell.text = ""
    paragraph = cell.paragraphs[0] if cell.paragraphs else cell.add_paragraph()
    
    # 设置段落居中
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    run = paragraph.add_run(str(text))
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    run.font.size = Pt(font_size)
    run.bold = bold
    
    # 设置单元格垂直居中
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    vAlign = OxmlElement('w:vAlign')
    vAlign.set(qn('w:val'), 'center')
    tcPr.append(vAlign)
    
    return run


def format_date(d, fmt="YYYY年MM月DD日"):
    """格式化日期"""
    if isinstance(d, date):
        return d.strftime("%Y年%m月%d日")
    return str(d)


def format_time(t, d=None):
    """格式化时间，包含日期"""
    if d is None:
        d = date.today()
    if isinstance(d, date) and isinstance(t, time):
        return f"{d.year}年{d.month}月{d.day}日{t.hour}时{t.minute:02d}分"
    return str(t)


def generate_work_order(form_data, output_path):
    """
    生成附件2 - 广州市增城自来水有限公司施工工单
    """
    doc = Document(TEMPLATE_WORK_ORDER)
    projects = form_data["projects"]
    
    # 查找并替换段落中的日期和工程编号
    for para in doc.paragraphs:
        if "日 期" in para.text or "工程编号" in para.text:
            # 重新设置段落内容
            para.clear()
            run1 = para.add_run(f"日 期：{format_date(form_data['project_date'])}                                ")
            run1.font.name = "宋体"
            run1._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
            
            run2 = para.add_run(f"工程编号：{form_data['project_code']}")
            run2.font.name = "宋体"
            run2._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
            break
    
    # 填充表格
    if doc.tables:
        table = doc.tables[0]
        
        # 第1行：现场负责人、开工日期（开工日期为第一单工程的施工日期）
        if len(table.rows) > 0:
            row = table.rows[0]
            # 现场负责人
            set_cell_text(row.cells[1], form_data["site_manager"])
            # 开工日期 - 使用第一个工程的施工日期
            first_construction_date = projects[0].get("construction_date", form_data["start_date"]) if projects else form_data["start_date"]
            set_cell_text(row.cells[4], format_date(first_construction_date))
        
        # 第2行：工程名称（左对齐，单个工程不加序号）
        if len(table.rows) > 1:
            row = table.rows[1]
            valid_projects = [p for p in projects if p.get("project_name")]
            if len(valid_projects) == 1:
                project_names = valid_projects[0]['project_name']
            else:
                project_names = "\n".join([f"{i+1}. {p['project_name']}" for i, p in enumerate(projects) if p.get("project_name")])
            set_cell_text(row.cells[1], project_names, center=False)
        
        # 第3行：施工地点（左对齐，单个工程不加序号）
        if len(table.rows) > 2:
            row = table.rows[2]
            valid_locations = [p for p in projects if p.get("location")]
            if len(valid_locations) == 1:
                locations = valid_locations[0]['location']
            else:
                locations = "\n".join([f"{i+1}. {p['location']}" for i, p in enumerate(projects) if p.get("location")])
            set_cell_text(row.cells[1], locations, center=False)
        
        # 第4行：管材、管径（去重并保持顺序）
        if len(table.rows) > 3:
            row = table.rows[3]
            # 管材（去重）
            materials_seen = []
            for p in projects:
                if p.get("material") and p["material"] not in materials_seen:
                    materials_seen.append(p["material"])
            set_cell_text(row.cells[1], "、".join(materials_seen))
            # 管径（去重）
            diameters_seen = []
            for p in projects:
                if p.get("diameter") and p["diameter"] not in diameters_seen:
                    diameters_seen.append(p["diameter"])
            set_cell_text(row.cells[4], "、".join(diameters_seen))
        
        # 第5行：供水服务部自行组织施工情况（左对齐，单个工程不加序号）
        if len(table.rows) > 4:
            row = table.rows[4]
            valid_descs = [p for p in projects if p.get("construction_desc")]
            if len(valid_descs) == 1:
                construction_descs = valid_descs[0]['construction_desc']
            else:
                construction_descs = "\n".join([f"{i+1}. {p['construction_desc']}" for i, p in enumerate(projects) if p.get("construction_desc")])
            set_cell_text(row.cells[1], construction_descs, center=False)
        
        # 第6行：是否涉及安装公司人员
        if len(table.rows) > 5:
            row = table.rows[5]
            involves = "是         ☑否" if not form_data["involves_installation"] else "☑是         否"
            set_cell_text(row.cells[1], involves)
        
        # 第7行：安装公司施工情况
        if len(table.rows) > 6:
            row = table.rows[6]
            if form_data["involves_installation"] and form_data.get("installation_desc"):
                set_cell_text(row.cells[1], form_data["installation_desc"])
        
        # 第8行：是否涉及分包单位
        if len(table.rows) > 7:
            row = table.rows[7]
            involves = "是         ☑否" if not form_data["involves_subcontract"] else "☑是         否"
            set_cell_text(row.cells[1], involves)
    
    # 保存文档
    output_file = os.path.join(output_path, "附件2--广州市增城自来水有限公司施工工单.docx")
    doc.save(output_file)
    return output_file


def generate_sign_record(form_data, project, project_index, output_path):
    """
    生成附件6 - 爆漏抢修施工情况及签证记录表
    每个工程单独生成一份
    """
    doc = Document(TEMPLATE_SIGN_RECORD)
    
    # 更新段落中的日期和工程编号
    for para in doc.paragraphs:
        if "日 期" in para.text or "工程编号" in para.text:
            para.clear()
            run1 = para.add_run(f"日 期：{format_date(form_data['project_date'])}                                ")
            run1.font.name = "宋体"
            run1._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
            
            run2 = para.add_run(f"工程编号：{form_data['project_code']}")
            run2.font.name = "宋体"
            run2._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
            break
    
    # 填充表格
    if doc.tables:
        table = doc.tables[0]
        
        # 获取项目数据
        project_name = project.get("project_name", "")
        location = project.get("location", "")
        construction_date = project.get("construction_date", date.today())
        materials = project.get("materials", [])
        safety = project.get("safety", {})
        
        # 第1行：工程名称
        if len(table.rows) > 0:
            row = table.rows[0]
            set_cell_text(row.cells[1], project_name)
        
        # 第2行：施工日期
        if len(table.rows) > 1:
            row = table.rows[1]
            set_cell_text(row.cells[1], format_date(construction_date))
        
        # 第3行：施工地点
        if len(table.rows) > 2:
            row = table.rows[2]
            set_cell_text(row.cells[1], location)
        
        # 第5行：是否全密扣围闭 (行索引4)
        if len(table.rows) > 4:
            row = table.rows[4]
            enclosure = "☑是       否" if safety.get("full_enclosure", True) else "是       ☑否"
            # 找到合适的单元格设置
            for cell in row.cells:
                if "是" in cell.text and "否" in cell.text:
                    set_cell_text(cell, enclosure)
                    break
        
        # 填充材料信息 (从第14行开始，行索引13)
        if materials and len(table.rows) > 13:
            for i, mat in enumerate(materials):
                if i >= 10:  # 最多10行材料
                    break
                row_idx = 13 + i
                if row_idx < len(table.rows):
                    row = table.rows[row_idx]
                    # 材料名称
                    if len(row.cells) > 0:
                        set_cell_text(row.cells[0], mat.get("name", ""))
                    # 型号
                    if len(row.cells) > 4:
                        set_cell_text(row.cells[4], mat.get("model", ""))
                    # 数量
                    if len(row.cells) > 8:
                        set_cell_text(row.cells[8], str(mat.get("quantity", "")))
                    # 单位
                    if len(row.cells) > 11:
                        set_cell_text(row.cells[11], mat.get("unit", ""))
        
        # 填充时间节点
        valve_close = project.get("valve_close_time")
        repair_complete = project.get("repair_complete_time")
        valve_open = project.get("valve_open_time")
        restore = project.get("restore_time")
        road_repair = project.get("road_repair_time")
        
        # 关阀时间 (行61)
        if len(table.rows) > 60:
            row = table.rows[60]
            if valve_close:
                time_str = format_time(valve_close, construction_date)
                for cell in row.cells[4:]:
                    set_cell_text(cell, time_str)
        
        # 管道修复完成时间 (行62)
        if len(table.rows) > 61:
            row = table.rows[61]
            if repair_complete:
                time_str = format_time(repair_complete, construction_date)
                for cell in row.cells[4:]:
                    set_cell_text(cell, time_str)
        
        # 开阀时间 (行63)
        if len(table.rows) > 62:
            row = table.rows[62]
            if valve_open:
                time_str = format_time(valve_open, construction_date)
                for cell in row.cells[4:]:
                    set_cell_text(cell, time_str)
        
        # 恢复正常供水时间 (行64)
        if len(table.rows) > 63:
            row = table.rows[63]
            if restore:
                time_str = format_time(restore, construction_date)
                for cell in row.cells[4:]:
                    set_cell_text(cell, time_str)
        
        # 道路修复完成时间 (行65)
        if len(table.rows) > 64:
            row = table.rows[64]
            if road_repair:
                time_str = format_time(road_repair, construction_date)
                for cell in row.cells[4:]:
                    set_cell_text(cell, time_str)
    
    # 保存文档
    output_file = os.path.join(output_path, f"附件6.{project_index}--爆漏抢修施工情况及签证记录表.docx")
    doc.save(output_file)
    return output_file


def generate_photo_document(form_data, output_path):
    """
    生成附件7 - 施工图片文档
    创建一个新的文档用于存放施工图片
    """
    doc = Document()
    
    # 设置页面边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
    
    # 添加标题
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("附件7")
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
    run.font.size = Pt(14)
    run.bold = True
    
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("施工图片")
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
    run.font.size = Pt(16)
    run.bold = True
    
    # 添加工程信息
    info_para = doc.add_paragraph()
    run = info_para.add_run(f"日期：{format_date(form_data['project_date'])}          工程编号：{form_data['project_code']}")
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
    run.font.size = Pt(10.5)
    
    doc.add_paragraph()  # 空行
    
    # 为每个工程创建图片占位区
    projects = form_data["projects"]
    for i, project in enumerate(projects):
        if not project.get("project_name"):
            continue
        
        # 工程名称
        project_title = doc.add_paragraph()
        run = project_title.add_run(f"{i+1}. {project['project_name']}")
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
        run.font.size = Pt(12)
        run.bold = True
        
        # 施工地点
        location_para = doc.add_paragraph()
        run = location_para.add_run(f"施工地点：{project.get('location', '')}")
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
        run.font.size = Pt(10.5)
        
        # 创建2x2的图片表格
        table = doc.add_table(rows=2, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # 设置表格边框
        tbl = table._tbl
        tblBorders = OxmlElement('w:tblBorders')
        for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            border = OxmlElement(f'w:{border_name}')
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), '4')
            border.set(qn('w:color'), '000000')
            tblBorders.append(border)
        tbl.tblPr.append(tblBorders)
        
        photo_labels = ["施工前", "施工中", "施工后", "修复完成"]
        
        for row_idx, row in enumerate(table.rows):
            row.height = Cm(6)
            for col_idx, cell in enumerate(row.cells):
                cell.width = Cm(7)
                label_idx = row_idx * 2 + col_idx
                
                # 添加标签
                para = cell.paragraphs[0]
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = para.add_run(f"【{photo_labels[label_idx]}】")
                run.font.name = "宋体"
                run._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
                run.font.size = Pt(10)
                run.bold = True
                
                # 添加占位提示
                para2 = cell.add_paragraph()
                para2.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run2 = para2.add_run("\n\n（请在此处插入图片）\n\n")
                run2.font.name = "宋体"
                run2._element.rPr.rFonts.set(qn('w:eastAsia'), "宋体")
                run2.font.size = Pt(9)
                run2.font.color.rgb = None  # 灰色
        
        doc.add_paragraph()  # 空行
    
    # 保存文档
    output_file = os.path.join(output_path, "附件7--施工图片.docx")
    doc.save(output_file)
    return output_file


def generate_all_documents(form_data, output_path):
    """
    生成所有文档
    """
    try:
        # 确保输出目录存在
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        
        generated_files = []
        
        # 1. 生成附件2 - 施工工单
        work_order_file = generate_work_order(form_data, output_path)
        generated_files.append(os.path.basename(work_order_file))
        
        # 2. 生成附件6 - 签证记录表（每个工程一份）
        projects = form_data["projects"]
        for i, project in enumerate(projects):
            if project.get("project_name"):
                sign_record_file = generate_sign_record(form_data, project, i + 1, output_path)
                generated_files.append(os.path.basename(sign_record_file))
        
        # 3. 生成附件7 - 施工图片
        photo_file = generate_photo_document(form_data, output_path)
        generated_files.append(os.path.basename(photo_file))
        
        return {
            "success": True,
            "files": generated_files,
            "output_path": output_path
        }
        
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }


if __name__ == "__main__":
    # 测试数据
    test_data = {
        "project_code": "增水施工-石滩（沙庄）-2025011201",
        "project_date": date.today(),
        "site_manager": "黄捷华",
        "start_date": date.today(),
        "pipe_materials": "PVC、钢塑",
        "involves_installation": False,
        "installation_desc": "",
        "involves_subcontract": False,
        "projects": [
            {
                "index": 1,
                "project_name": "沙庄土江北路de32管维修",
                "location": "沙庄土江北路",
                "diameter": "de32",
                "material": "PVC",
                "water_loss": 5,
                "construction_date": date.today(),
                "construction_desc": "安装H25哈夫节1个。",
                "materials": [
                    {"name": "哈夫节", "model": "H25", "quantity": 1, "unit": "个"}
                ],
                "valve_close_time": time(10, 53),
                "repair_complete_time": time(11, 3),
                "valve_open_time": time(11, 3),
                "restore_time": time(11, 3),
                "road_repair_time": time(11, 3),
                "safety": {
                    "full_enclosure": True,
                    "safety_helmet": True,
                    "safety_light": True,
                    "work_support": True
                }
            }
        ]
    }
    
    output_dir = os.path.join(os.path.dirname(__file__), "test_output")
    result = generate_all_documents(test_data, output_dir)
    print(result)

