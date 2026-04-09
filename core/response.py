"""
Response utility functions and common response messages for API responses.
"""


def success_response(data, code, message):
    return {
        "version": "1.0.0",
        "data": data,
        "statusCode": code,
        "message": message,
        "isSuccess": True
    }


def fail_response(code, message, errors=None):
    return {
        "version": "1.0.0",
        "data": {},
        "statusCode": code,
        "message": message,
        "errors": errors,
        "isSuccess": False
    }