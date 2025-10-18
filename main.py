import time

from src.files.files_handler import VideoFileHandler
from src.database.manager import DatabaseManager as DatabaseHandler
from src.config import setup_logger

class MyPeriodicClass:
    def __init__(self):
        self.counter = 0
        ## configuraraciones iniciales aquí
        self.logger = setup_logger('MyPeriodicClass')
        self.files_handler = VideoFileHandler()
        self.database_handler = DatabaseHandler()
    

    def run(self):
        self.counter += 1
        self.logger.info(f"Running class instance {self.counter} at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        ## recuperar y procesar el ultimo video

        latest_video = self.files_handler.get_latest_video("/app/videos/habitacion")
        if latest_video:
            self.logger.info(f"Latest video found: {latest_video}")
            ## grabar en base de datos
            self.database_handler.save_video(latest_video)

        else:
            self.logger.info("No video found.")

        


if __name__ == "__main__":
    my_class = MyPeriodicClass()
    while True:
        my_class.run()
        time.sleep(60)  # Wait 1 minute