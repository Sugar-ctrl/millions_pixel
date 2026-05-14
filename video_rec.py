import pygame
import cv2
import numpy as np
from pathlib import Path
import os

class VideoExporter:
    def __init__(self, output_path="output.mp4", fps=30, screen_size=(800,500), buffer_size=30):
        self.frames = []
        self.output_path = output_path
        self.fps = fps
        self.frame_size = screen_size
        # 缓冲区相关属性
        self.frame_buffer = []
        self.buffer_size = buffer_size  # 缓冲区大小（帧数）
        # 初始化视频写入器
        self.fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # 编码格式 # type: ignore
        self.writer = cv2.VideoWriter(
            self.output_path,
            self.fourcc,
            self.fps,
            self.frame_size
        )

        self.close = self.export

    def _flush_buffer(self):
        """将缓冲区中的所有帧写入视频文件并清空缓冲区"""
        for frame in self.frame_buffer:
            self.writer.write(frame)
        self.frame_buffer.clear()

    def add_frame(self, surface: pygame.Surface, others): # others没用，为了兼容
        """添加 Pygame Surface 到帧列表（使用缓冲区）"""
        # 转换为 OpenCV 兼容的格式
        frame = pygame.surfarray.array3d(surface)  # 获取三维数组 (width, height, 3)
        frame = frame.transpose([1, 0, 2])        # 转置为 (height, width, 3)
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)  # RGB转BGR
        
        # 首次添加时记录尺寸，后续校验一致性
        if self.frame_size is None:
            self.frame_size = (frame.shape[1], frame.shape[0])  # (width, height)
        else:
            assert (frame.shape[1], frame.shape[0]) == self.frame_size
        
        # 添加到缓冲区
        self.frame_buffer.append(frame)
        
        # 缓冲区满时批量写入
        if len(self.frame_buffer) >= self.buffer_size:
            self._flush_buffer()

    def export(self):
        """导出为视频文件"""

        # 创建输出目录
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # 刷新缓冲区中剩余的帧
        self._flush_buffer()
        
        self.writer.release()
        print(f"视频已保存至: {os.path.abspath(self.output_path)}")
