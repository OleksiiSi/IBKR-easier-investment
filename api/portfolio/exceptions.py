from django.http import JsonResponse


class SyncError(Exception):
    def __init__(self, response: JsonResponse):
        self.response = response
