from queue import Queue, Empty

from app.schema.progress_schema import ProgressEvent

class ProgressService:

    def __init__(self):
        self.queue = Queue()

    def publish(
        self,
        percent: int,
        message: str,
        completed: bool = False,
        error: bool = False
    ):

        self.queue.put(
            ProgressEvent(
                percent=percent,
                message=message,
                completed=completed,
                error=error
            )
        )

    def next_event(self):
        try:
            return self.queue.get_nowait()
        except Empty:
            return None

    def clear(self):
        while not self.queue.empty():
            self.queue.get_nowait()