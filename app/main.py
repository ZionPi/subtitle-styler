from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
import os
import io
import pysubs2

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# --- 1. 分辨率预设 ---
RESOLUTION_PRESETS = {
    "1080p": {"w": 1920, "h": 1080, "label": "横屏 1080P (1920x1080)"},
    "720p":  {"w": 1280, "h": 720,  "label": "横屏 720P (1280x720)"},
    "douyin": {"w": 1080, "h": 1920, "label": "抖音/TikTok竖屏 (1080x1920)"},
    "redbook": {"w": 1242, "h": 1660, "label": "小红书竖屏 (1242x1660)"},
    "wechat": {"w": 1080, "h": 1260, "label": "视频号 (1080x1260)"},
    "2k": {"w": 2560, "h": 1440, "label": "横屏 2K (2560x1440)"},
}

# --- 2. 字体列表 (已扩充) ---
FONT_LIST = [
    {"name": "SimHei", "label": "黑体 (SimHei) - 推荐"},
    {"name": "Microsoft YaHei", "label": "微软雅黑 (Win)"},
    {"name": "SimSun", "label": "宋体 (Win)"},
    {"name": "KaiTi", "label": "楷体 (Win)"},
    {"name": "Arial", "label": "Arial (通用无衬线)"},
    {"name": "Arial Black", "label": "Arial Black (特粗)"},
    {"name": "Impact", "label": "Impact (极粗)"},
    {"name": "Times New Roman", "label": "Times New Roman"},
    {"name": "Helvetica", "label": "Helvetica (Mac)"},
    {"name": "PingFang SC", "label": "苹方 (Mac)"},
    {"name": "Hiragino Sans GB", "label": "冬青黑体 (Mac)"},
    {"name": "Lantinghei SC", "label": "兰亭黑 (Mac)"},
    {"name": "HanyiWenHei", "label": "文黑"},
    {"name": "YouYuan", "label": "幼圆"}
]

# --- 3. 风格预设 (增加了 bold 属性) ---
STYLE_PRESETS = [
    {
        "name": "经典电影",
        "bg_color": "#FFC400", # 纯正黄
        "outline_color": "#000000",
        "outline_width": 2.5,
        "font_size": 55,
        "font_family": "SimHei",
        "bold": True  # 强制加粗
    },
    {
        "name": "标准白字",
        "bg_color": "#FFFFFF",
        "outline_color": "#000000",
        "outline_width": 2.0,
        "font_size": 52,
        "font_family": "Microsoft YaHei",
        "bold": False
    },
    {
        "name": "综艺特效",
        "bg_color": "#00FFFF", 
        "outline_color": "#003366", 
        "outline_width": 3.0,
        "font_size": 65,
        "font_family": "Arial Black", # 字体本身就很粗
        "bold": False
    },
    {
        "name": "粉色可爱",
        "bg_color": "#FF69B4",
        "outline_color": "#FFFFFF", 
        "outline_width": 3.5, # 更粗的白边
        "font_size": 58,
        "font_family": "YouYuan", # 幼圆通常不加粗才可爱，但你可以改
        "bold": True
    },
    {
        "name": "极简黑白",
        "bg_color": "#FFFFFF",
        "outline_color": "#000000",
        "outline_width": 4.0, 
        "font_size": 60,
        "font_family": "Impact",
        "bold": False
    }
]

# --- 数据模型 ---

class SubtitleItem(BaseModel):
    id: int
    start: int
    end: int
    text: str

class StyleConfig(BaseModel):
    font_family: str
    font_size: int
    primary_color: str
    outline_color: str
    outline_width: float
    bold: bool = False # 新增

class ExportRequest(BaseModel):
    filename: str
    subtitles: List[SubtitleItem]
    style: StyleConfig
    video_width: int
    video_height: int

# --- 辅助函数 ---
def hex_to_rgba(hex_color: str):
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6:
        return pysubs2.Color(255, 255, 255)
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return pysubs2.Color(r, g, b)

# --- 路由 ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/config")
async def get_config():
    return {
        "resolutions": RESOLUTION_PRESETS,
        "fonts": FONT_LIST,
        "presets": STYLE_PRESETS
    }

@app.post("/api/upload")
async def upload_srt(file: UploadFile = File(...)):
    try:
        content_bytes = await file.read()
        # 简单处理编码兼容
        try: content_str = content_bytes.decode('utf-8')
        except: 
            try: content_str = content_bytes.decode('gbk')
            except: raise HTTPException(400, "编码错误")

        subs = pysubs2.SSAFile.from_string(content_str)
        subtitle_data = []
        for index, event in enumerate(subs):
            subtitle_data.append({
                "id": index,
                "start": event.start,
                "end": event.end,
                "text": event.text.replace(r"\N", "\n")
            })
        return {"filename": file.filename, "subtitles": subtitle_data}
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/api/export")
async def export_ass(data: ExportRequest):
    try:
        ssa = pysubs2.SSAFile()
        ssa.info['PlayResX'] = data.video_width
        ssa.info['PlayResY'] = data.video_height
        
        style_name = "Default"
        my_style = pysubs2.SSAStyle()
        my_style.fontname = data.style.font_family
        my_style.fontsize = data.style.font_size
        my_style.primarycolor = hex_to_rgba(data.style.primary_color)
        my_style.outlinecolor = hex_to_rgba(data.style.outline_color)
        my_style.outline = data.style.outline_width
        my_style.alignment = 2
        my_style.marginv = int(data.video_height * 0.05)
        
        # 关键修改：应用加粗
        my_style.bold = data.style.bold
        
        ssa.styles = {style_name: my_style}
        
        for sub in data.subtitles:
            event = pysubs2.SSAEvent(
                start=sub.start,
                end=sub.end,
                text=sub.text.replace("\n", r"\N"),
                style=style_name
            )
            ssa.events.append(event)
            
        output_str = ssa.to_string("ass")
        filename_base = os.path.splitext(data.filename)[0]
        export_filename = f"{filename_base}_styled.ass"
        
        return StreamingResponse(
            io.BytesIO(output_str.encode('utf-8')),
            media_type="application/octet-stream",
            headers={"Content-Disposition": f"attachment; filename={export_filename}"}
        )
    except Exception as e:
        raise HTTPException(500, str(e))