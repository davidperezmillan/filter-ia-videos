"""
Modelos de datos para la base de datos del bot
"""

from dataclasses import dataclass
from typing import Optional, Any
from datetime import datetime
import json


@dataclass
class Video:
    id: int
    filename: str
    filepath: str
    file_size: Optional[int]
    added_at: datetime
    analyzed: bool
    analysis_result: Optional[Any] # Puede ser un diccionario u otro tipo de datos

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "filename": self.filename,
            "filepath": self.filepath,
            "file_size": self.file_size,
            "added_at": self.added_at.isoformat(),
            "analyzed": self.analyzed,
            "analysis_result": self.analysis_result
        }