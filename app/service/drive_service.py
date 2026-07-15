from pathlib import Path
from datetime import datetime

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from app.core.config import get_settings
from app.core.progress import progress

from app.schema.drive_schema import (
    UploadedFile,
    UploadResult
)

settings = get_settings()

class DriveService:

    def __init__(self):
        settings = get_settings()

        credentials = Credentials(
            token=None,
            refresh_token=settings.google_refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
            scopes=[
                "https://www.googleapis.com/auth/drive"
            ]
        )

        credentials.refresh(Request())

        self.service = build(
            "drive",
            "v3",
            credentials=credentials
        )

        self.parent_folder = settings.google_drive_parent_folder

    # Busca Carpeta
    def _find_folder(
        self,
        parent: str,
        name: str
    ):

        query = (
            f"'{parent}' in parents "
            f"and mimeType='application/vnd.google-apps.folder' "
            f"and name='{name}' "
            f"and trashed=false"
        )

        response = self.service.files().list(
            q=query,
            fields="files(id,name)"
        ).execute()

        files = response.get("files", [])

        return files[0] if files else None
    
    # Crear Carpeta
    def _create_folder(
        self,
        parent: str,
        name: str
    ):

        metadata = {
            "name": name,
            "parents": [parent],
            "mimeType": "application/vnd.google-apps.folder"
        }

        return self.service.files().create(
            body=metadata,
            fields="id,name"
        ).execute()
    
    # Obtener carpeta del año
    def _get_year_folder(self):

        year = str(datetime.now().year)

        folder = self._find_folder(
            self.parent_folder,
            year
        )

        if folder:
            return folder

        return self._create_folder(
            self.parent_folder,
            year
        )

    # Obtener carpeta del mes
    def _get_month_folder(self):

        year_folder = self._get_year_folder()

        month = datetime.now().strftime("%B_%Y")

        folder = self._find_folder(
            year_folder["id"],
            month
        )

        if folder:
            return folder

        return self._create_folder(
            year_folder["id"],
            month
        )

    # Subir un archivo
    def _upload_file(
        self,
        folder_id: str,
        file: str
    ):

        path = Path(file)

        metadata = {
            "name": path.name,
            "parents": [folder_id]
        }

        media = MediaFileUpload(
            file,
            resumable=True
        )

        response = self.service.files().create(
            body=metadata,
            media_body=media,
            fields="id,name"
        ).execute()

        return UploadedFile(
            file_id=response["id"],
            name=response["name"]
        )
    
    # Subir documentos
    def upload_documents(
        self,
        files: list[str]
    ):

        month_folder = self._get_month_folder()

        uploaded = []

        total = len(files)

        for index, file in enumerate(files, start=1):

            percent = 50 + int((index / total) * 45)

            progress.publish(
                percent=percent,
                message=f"[{index}/{total}] Subiendo {Path(file).name}..."
            )

            uploaded.append(
                self._upload_file(
                    month_folder["id"],
                    file
                )
            )

        progress.publish(
            percent=100,
            message="Proceso completado correctamente.",
            completed=True
        )

        return UploadResult(
            folder_name=month_folder["name"],
            folder_id=month_folder["id"],
            uploaded=uploaded
        )

    # Eliminar temporales
    def delete_local_files(
        self,
        files: list[str]
    ):

        for file in files:

            path = Path(file)

            if path.exists():

                try:
                    path.unlink()

                except PermissionError:
                    pass
    
