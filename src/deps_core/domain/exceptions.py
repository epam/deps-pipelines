class HumanReadableException(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class APIError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(self)
        self.message = message
        if status_code is not None:
            self.status_code = status_code

    def to_dict(self):
        error_dict = dict()
        error_dict["message"] = self.message
        return error_dict


class StorageError(Exception):
    pass


class BadPrimaryKeyError(StorageError):
    pass


class OperationError(StorageError):
    pass


class AckMessageError(Exception):
    pass


class RejectMessageError(Exception):
    pass


class ReceiveMessageError(Exception):
    pass


class PublishMessageError(Exception):
    pass


class FileNotFound(Exception):
    pass


class StorageNotFound(Exception):
    pass


class FileAlreadyExists(Exception):
    pass


class FileStorageRequestError(Exception):
    pass


class OCRServiceError(Exception):
    pass


class OCRError(OCRServiceError):
    pass


class OCREngineNotFoundError(OCRServiceError):
    pass


class FieldNotFoundError(Exception):
    pass


class TableServiceError(Exception):
    pass


class TablesHTTPError(TableServiceError):
    pass


class TablesRequestFailsError(TableServiceError):
    pass


class TablesValidationError(TableServiceError):
    pass


class OMRServiceError(Exception):
    pass


class OMRRequestError(OMRServiceError):
    pass


class OMRHTTPError(OMRServiceError):
    pass


class OMRDataValidationError(OMRServiceError):
    pass
