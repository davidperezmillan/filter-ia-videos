"""
File handling utilities for video processing.
"""

import os
import logging
from typing import Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class VideoFileHandler:
    """
    Handles video file operations including finding the latest video in a directory.
    """

    # Common video file extensions
    VIDEO_EXTENSIONS = {
        '.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm',
        '.m4v', '.3gp', '.mpg', '.mpeg', '.ts', '.mts'
    }

    @staticmethod
    def get_latest_video(directory_path: str) -> Optional[Tuple[str, float]]:
        """
        Find the most recently modified video file in the specified directory.

        Args:
            directory_path: Path to the directory to search

        Returns:
            Tuple of (file_path, modification_time) for the latest video,
            or None if no videos found or directory doesn't exist
        """
        try:
            # Convert to Path object for better path handling
            directory = Path(directory_path)

            # Check if directory exists
            if not directory.exists():
                logger.warning(f"Directory does not exist: {directory_path}")
                return None

            if not directory.is_dir():
                logger.error(f"Path is not a directory: {directory_path}")
                return None

            # Find all video files in the directory
            video_files = []
            for file_path in directory.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in VideoFileHandler.VIDEO_EXTENSIONS:
                    try:
                        # Get modification time
                        mod_time = file_path.stat().st_mtime
                        video_files.append((str(file_path), mod_time))
                    except OSError as e:
                        logger.warning(f"Could not access file {file_path}: {e}")
                        continue

            if not video_files:
                logger.info(f"No video files found in directory: {directory_path}")
                return None

            # Sort by modification time (most recent first) and return the first one
            video_files.sort(key=lambda x: x[1], reverse=True)
            latest_video = video_files[0]

            logger.info(f"Found latest video: {latest_video[0]} (modified: {latest_video[1]})")
            return latest_video

        except Exception as e:
            logger.error(f"Error searching for latest video in {directory_path}: {e}")
            return None

    @staticmethod
    def get_video_files(directory_path: str) -> list:
        """
        Get all video files in a directory, sorted by modification time (newest first).

        Args:
            directory_path: Path to the directory to search

        Returns:
            List of tuples (file_path, modification_time)
        """
        try:
            directory = Path(directory_path)

            if not directory.exists() or not directory.is_dir():
                return []

            video_files = []
            for file_path in directory.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in VideoFileHandler.VIDEO_EXTENSIONS:
                    try:
                        mod_time = file_path.stat().st_mtime
                        video_files.append((str(file_path), mod_time))
                    except OSError:
                        continue

            # Sort by modification time (newest first)
            video_files.sort(key=lambda x: x[1], reverse=True)
            return video_files

        except Exception as e:
            logger.error(f"Error getting video files from {directory_path}: {e}")
            return []

    @staticmethod
    def get_video_info(file_path: str) -> Optional[dict]:
        """
        Get information about a video file.

        Args:
            file_path: Path to the video file

        Returns:
            Dictionary with file information or None if file doesn't exist
        """
        try:
            path = Path(file_path)

            if not path.exists() or not path.is_file():
                return None

            stat = path.stat()

            return {
                'path': str(path),
                'filename': path.name,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'extension': path.suffix.lower()
            }

        except Exception as e:
            logger.error(f"Error getting video info for {file_path}: {e}")
            return None


def get_latest_video_from_directory(directory_path: str) -> Optional[str]:
    """
    Convenience function to get the path of the latest video in a directory.

    Args:
        directory_path: Path to the directory to search

    Returns:
        Path to the latest video file, or None if not found
    """
    result = VideoFileHandler.get_latest_video(directory_path)
    return result[0] if result else None


# Example usage
if __name__ == "__main__":
    # Example: Get latest video from videos directory
    videos_dir = "/app/videos"

    latest_video = get_latest_video_from_directory(videos_dir)
    if latest_video:
        print(f"Latest video found: {latest_video}")

        # Get detailed info
        info = VideoFileHandler.get_video_info(latest_video)
        if info:
            print(f"File size: {info['size']} bytes")
            print(f"Modified: {info['modified']}")
    else:
        print(f"No videos found in {videos_dir}")
