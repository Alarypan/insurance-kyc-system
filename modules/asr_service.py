"""
阿里云 Paraformer 语音转写服务
支持本地音频文件识别，使用 dashscope SDK 实时识别接口
"""

import os
import tempfile
from pathlib import Path
from http import HTTPStatus


class ASRService:
    """语音转写服务（基于阿里云Paraformer）"""

    SUPPORTED_FORMATS = {"wav", "mp3", "m4a", "ogg", "flac", "aac", "opus", "wma"}

    def __init__(self, api_key: str = None):
        import dashscope
        self.api_key = api_key or os.environ.get("TONGYI_API_KEY")
        if not self.api_key:
            self._load_api_key()
        if self.api_key:
            dashscope.api_key = self.api_key

    def _load_api_key(self):
        """从.env文件加载API Key"""
        env_paths = [
            Path(__file__).parent.parent / ".env",
            Path.home() / "Desktop" / "潘冰清内容工作台" / ".env",
            Path.home() / "Desktop" / "insurance-kyc-system" / ".env",
        ]
        for env_path in env_paths:
            if env_path.exists():
                with open(env_path, "r") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            key, value = line.split("=", 1)
                            if key.strip() == "TONGYI_API_KEY":
                                self.api_key = value.strip()
                                import dashscope
                                dashscope.api_key = self.api_key
                                return

    def transcribe_file(self, file_path: str) -> dict:
        """
        识别本地音频文件

        Args:
            file_path: 音频文件的绝对路径

        Returns:
            dict: {"text": 识别文本, "duration_seconds": 音频时长}
        """
        from dashscope.audio.asr import Recognition

        suffix = Path(file_path).suffix.lstrip(".").lower()
        if suffix not in self.SUPPORTED_FORMATS:
            raise ValueError(f"不支持的音频格式: .{suffix}，支持: {', '.join(self.SUPPORTED_FORMATS)}")

        recognition = Recognition(
            model="paraformer-realtime-v2",
            format=suffix,
            sample_rate=16000,
            language_hints=["zh", "en"],
            callback=None,
        )

        result = recognition.call(file_path)

        if result.status_code == HTTPStatus.OK:
            sentences = result.get_sentence()
            if sentences:
                full_text = "".join(s.get("text", "") for s in sentences)
                # 估算时长（从最后一个sentence的end_time获取）
                duration_ms = 0
                for s in sentences:
                    end = s.get("end_time", 0)
                    if end > duration_ms:
                        duration_ms = end
                return {
                    "text": full_text,
                    "duration_seconds": duration_ms / 1000.0,
                    "sentence_count": len(sentences),
                }
            else:
                return {"text": "", "duration_seconds": 0, "sentence_count": 0}
        else:
            raise Exception(f"语音识别失败: {result.message}")

    def transcribe_uploaded_file(self, uploaded_file) -> dict:
        """
        识别 Streamlit 上传的文件对象

        Args:
            uploaded_file: st.file_uploader 返回的 UploadedFile 对象

        Returns:
            dict: {"text": 识别文本, "duration_seconds": 音频时长}
        """
        suffix = Path(uploaded_file.name).suffix
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(uploaded_file.getbuffer())
            tmp_path = tmp.name

        try:
            return self.transcribe_file(tmp_path)
        finally:
            os.unlink(tmp_path)
