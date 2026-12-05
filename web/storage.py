from django.core.files.storage import FileSystemStorage


class OverwriteStorage(FileSystemStorage):
    """Keep the original storage import available to historical migrations."""
