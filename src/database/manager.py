"""
Gestor de base de datos para el bot de Telegram
"""

import sqlite3
import os
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from contextlib import contextmanager

from .models import Video
from ..config import setup_logger


class DatabaseManager:
    """Gestor principal de la base de datos SQLite"""
    
    def __init__(self, db_path: str = "data/analyze_data.db"):
        """
        Inicializar el gestor de base de datos
        
        Args:
            db_path: Ruta al archivo de base de datos SQLite
        """
        self.db_path = db_path
        self.logger = setup_logger('database_manager')
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Inicializar base de datos
        self._init_database()
        
        self.logger.info(f"Base de datos inicializada en: {db_path}")
    
    @contextmanager
    def get_connection(self):
        """Context manager para conexiones a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Para acceder a columnas por nombre
        try:
            yield conn
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Error en operación de base de datos: {e}")
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """Inicializar las tablas de la base de datos"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Tabla de usuarios
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS videos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    filepath TEXT NOT NULL,
                    file_size INTEGER,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    analyzed BOOLEAN DEFAULT 0,
                    analysis_result TEXT
                )
            """)
            
            
            # Índices para mejorar rendimiento
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_videos_filename ON videos(filename)")
            
            conn.commit()
            self.logger.info("Tablas de base de datos creadas correctamente")
    
    # MÉTODOS PARA USUARIOS
    def save_video(self, video: Video) -> int:
        """
        Guardar un video en la base de datos
        
        Args:
            video: Instancia de Video a guardar
            
        Returns:
            ID del video guardado
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO videos (filename, filepath, file_size, added_at, analyzed, analysis_result)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                video.filename,
                video.filepath,
                video.file_size,
                video.added_at.isoformat(),
                int(video.analyzed),
                json.dumps(video.analysis_result) if video.analysis_result else None
            ))
            conn.commit()
            video_id = cursor.lastrowid
            self.logger.info(f"Video guardado con ID: {video_id}")
            return video_id
        
    def video_exists(self, filename: str) -> bool:
        """
        Verificar si un video existe en la base de datos por su nombre de archivo
        
        Args:
            filename: Nombre del archivo del video
            
        Returns:
            True si el video existe, False en caso contrario
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM videos WHERE filename = ?", (filename,))
            count = cursor.fetchone()[0]
            exists = count > 0
            self.logger.debug(f"Video '{filename}' existe: {exists}")
            return exists
        
    def get_all_videos(self) -> List[Video]:
        """
        Obtener todos los videos almacenados en la base de datos
        
        Returns:
            Lista de instancias de Video
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM videos")
            rows = cursor.fetchall()
            videos = []
            for row in rows:
                analysis_result = json.loads(row["analysis_result"]) if row["analysis_result"] else None
                video = Video(
                    id=row["id"],
                    filename=row["filename"],
                    filepath=row["filepath"],
                    file_size=row["file_size"],
                    added_at=datetime.fromisoformat(row["added_at"]),
                    analyzed=bool(row["analyzed"]),
                    analysis_result=analysis_result
                )
                videos.append(video)
            self.logger.info(f"Obtenidos {len(videos)} videos de la base de datos")
            return videos