"""
Error handling middleware for IoT SaaS Platform

Centralized error handling and exception formatting.
"""

import traceback
from typing import Callable

from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

logger = structlog.get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Error handling middleware for FastAPI applications.
    
    Catches and formats all exceptions consistently.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and handle exceptions.
        
        Args:
            request: HTTP request
            call_next: Next middleware in chain
            
        Returns:
            Response: HTTP response or formatted error response
        """
        try:
            response = await call_next(request)
            return response
        except HTTPException as e:
            return self._handle_http_exception(e, request)
        except Exception as e:
            return self._handle_general_exception(e, request)
    
    def _handle_http_exception(self, exc: HTTPException, request: Request) -> JSONResponse:
        """
        Handle HTTP exceptions.
        
        Args:
            exc: HTTP exception
            request: HTTP request
            
        Returns:
            JSONResponse: Formatted error response
        """
        logger.warning(
            "HTTP exception",
            status_code=exc.status_code,
            detail=exc.detail,
            url=str(request.url),
            method=request.method
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "type": "http_error",
                    "code": exc.status_code,
                    "message": exc.detail,
                    "timestamp": "2024-01-01T00:00:00Z"
                }
            }
        )
    
    def _handle_general_exception(self, exc: Exception, request: Request) -> JSONResponse:
        """
        Handle general exceptions.
        
        Args:
            exc: General exception
            request: HTTP request
            
        Returns:
            JSONResponse: Formatted error response
        """
        logger.error(
            "Unhandled exception",
            error=str(exc),
            traceback=traceback.format_exc(),
            url=str(request.url),
            method=request.method
        )
        
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "type": "internal_error",
                    "code": 500,
                    "message": "Internal server error",
                    "timestamp": "2024-01-01T00:00:00Z"
                }
            }
        )
