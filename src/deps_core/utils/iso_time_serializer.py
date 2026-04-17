import datetime
import json
import re

from dateutil import parser


class IsoTimeEncoder(json.JSONEncoder):
    def default(self, obj):  # pylint: disable=method-hidden
        if isinstance(obj, datetime.date):
            return obj.isoformat()
        return super(IsoTimeEncoder, self).default(obj)


class IsoTimeDecoder(json.JSONDecoder):
    def __init__(self, *args, **kwargs):
        json.JSONDecoder.__init__(self, object_hook=self.object_hook, *args, **kwargs)

    @staticmethod
    def _string_to_datetime(string):
        try:
            if re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", string):
                return parser.parse(timestr=string)
        except (ValueError, OverflowError, TypeError):
            pass
        return string

    def object_hook(self, obj):  # pylint: disable=method-hidden
        return {
            key: IsoTimeDecoder._string_to_datetime(value) for key, value in obj.items()
        }
