#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复的模型集成器 - 简化版本
"""

import os
import json
import subprocess
import tempfile
from datetime import datetime

class ModelIntegrator:
    def __init__(self, model_path=None, python_env_path=None):
        self.model_path = model_path
        self.python_env_path = python_env_path or "python"
        self.is_available = self._check_model_availability()
    
    def _check_model_availability(self):
        """检查模型是否可用"""
        if not self.model_path:
            return False
        
        if not os.path.exists(self.model_path):
            return False
        
        if not self.model_path.lower().endswith('.pt'):
            return False
        
        if os.path.getsize(self.model_path) < 1024:  # 至少1KB
            return False
        
        return True
    
    def get_model_info(self):
        """获取模型信息"""
        if not self.is_available:
            return {
                'available': False,
                'error': '模型文件不可用或路径错误'
            }
        
        try:
            return {
                'available': True,
                'model_path': self.model_path,
                'file_size': os.path.getsize(self.model_path),
                'python_env': self.python_env_path
            }
        except Exception as e:
            return {
                'available': False,
                'error': f'获取模型信息失败: {str(e)}'
            }
    
    def detect_image(self, image_path, conf_threshold=0.25, iou_threshold=0.45):
        """检测图片"""
        if not self.is_available:
            return {
                'success': False,
                'error': '模型不可用'
            }
        
        try:
            # 创建检测脚本
            script_path, result_path = self._create_detection_script(
                image_path, conf_threshold, iou_threshold
            )
            
            # 运行检测
            success, output = self._run_detection(script_path)
            
            if success:
                # 读取结果
                result = self._read_detection_result(result_path)
                return result
            else:
                return {
                    'success': False,
                    'error': f'检测脚本执行失败: {output}'
                }
        
        except Exception as e:
            return {
                'success': False,
                'error': f'检测过程出错: {str(e)}'
            }
    
    def _create_detection_script(self, image_path, conf_threshold, iou_threshold):
        """创建检测脚本"""
        temp_dir = tempfile.gettempdir()
        script_file = os.path.join(temp_dir, f"detect_{os.getpid()}.py")
        result_file = os.path.join(temp_dir, f"result_{os.getpid()}.json")
        
        # 使用绝对路径避免编码问题
        abs_image_path = os.path.abspath(image_path)
        abs_model_path = os.path.abspath(self.model_path)
        abs_result_path = os.path.abspath(result_file)
        
        # 创建最简单的检测脚本
        script_content = f'''import sys
import os
import json
from datetime import datetime

def main():
    try:
        # 导入库
        from ultralytics import YOLO
        import numpy as np
        
        # 加载模型
        model = YOLO(r"{abs_model_path}")
        
        # 执行检测
        results = model.predict(
            source=r"{abs_image_path}",
            conf={conf_threshold},
            iou={iou_threshold},
            save=False,
            verbose=False
        )
        
        # 处理结果
        detections = []
        if results and len(results) > 0:
            result = results[0]
            if hasattr(result, 'boxes') and result.boxes is not None:
                for i, box in enumerate(result.boxes):
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0].cpu().numpy())
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = result.names.get(class_id, f"class_{{class_id}}")
                    
                    detections.append({{
                        "id": i + 1,
                        "class_id": class_id,
                        "class_name": class_name,
                        "confidence": confidence,
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "area": float((x2 - x1) * (y2 - y1)),
                        "center": {{
                            "x": float((x1 + x2) / 2),
                            "y": float((y1 + y2) / 2)
                        }}
                    }})
        
        # 计算统计
        total_detections = len(detections)
        classes_detected = list(set([d["class_name"] for d in detections]))
        confidence_scores = [d["confidence"] for d in detections]
        
        stats = {{
            "total_detections": total_detections,
            "classes_detected": classes_detected,
            "confidence_avg": float(np.mean(confidence_scores)) if confidence_scores else 0.0,
            "confidence_max": float(np.max(confidence_scores)) if confidence_scores else 0.0,
            "confidence_min": float(np.min(confidence_scores)) if confidence_scores else 0.0
        }}
        
        # 保存结果
        result_data = {{
            "success": True,
            "detections": detections,
            "stats": stats,
            "image_path": r"{abs_image_path}",
            "detection_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }}
        
        with open(r"{abs_result_path}", "w", encoding="utf-8") as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {{
            "success": False,
            "error": str(e),
            "image_path": r"{abs_image_path}",
            "detection_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }}
        
        try:
            with open(r"{abs_result_path}", "w", encoding="utf-8") as f:
                json.dump(error_result, f, ensure_ascii=False, indent=2)
        except:
            pass

if __name__ == "__main__":
    main()
'''
        
        # 写入脚本文件
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        return script_file, result_file
    
    def _run_detection(self, script_path):
        """运行检测脚本"""
        try:
            cmd = [self.python_env_path, script_path]
            
            # 使用更安全的编码处理
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore',  # 忽略编码错误
                timeout=300,
                cwd=os.path.dirname(script_path),
                env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}  # 设置Python输出编码
            )
            
            # 清理脚本文件
            try:
                os.unlink(script_path)
            except:
                pass
            
            if result.returncode == 0:
                return True, result.stdout
            else:
                # 安全地处理输出，避免编码问题
                stdout_safe = result.stdout if result.stdout else ""
                stderr_safe = result.stderr if result.stderr else ""
                
                print(f"Script execution failed with return code {result.returncode}")
                print(f"STDOUT: {stdout_safe}")
                print(f"STDERR: {stderr_safe}")
                return False, stderr_safe
                
        except subprocess.TimeoutExpired:
            print("Detection script timeout")
            return False, "检测脚本执行超时"
        except Exception as e:
            print(f"Run detection error: {e}")
            return False, f"运行检测脚本时发生错误: {str(e)}"
    
    def _read_detection_result(self, result_path):
        """读取检测结果"""
        try:
            if os.path.exists(result_path):
                with open(result_path, 'r', encoding='utf-8') as f:
                    result = json.load(f)
                
                # 清理结果文件
                try:
                    os.unlink(result_path)
                except:
                    pass
                
                return result
            else:
                return {
                    'success': False,
                    'error': '结果文件不存在'
                }
        except Exception as e:
            return {
                'success': False,
                 'error': f'读取结果失败: {str(e)}'
             }


# 全局模型集成器
_global_integrator = None

def get_global_integrator():
    """获取全局模型集成器"""
    return _global_integrator

def init_global_integrator(model_path, python_env_path=None):
    """初始化全局模型集成器"""
    global _global_integrator
    _global_integrator = ModelIntegrator(model_path, python_env_path)
    return _global_integrator
