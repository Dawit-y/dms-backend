from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
import math


class CustomPagination(PageNumberPagination):
    page_size_query_param = "per_page"

    def get_paginated_response(self, data):
        total = self.page.paginator.count
        per_page = self.get_page_size(self.request)
        current_page = self.page.number
        total_pages = math.ceil(total / per_page) if per_page else 1

        return Response(
            {
                "pagination": {
                    "current_page": current_page,
                    "per_page": per_page,
                    "total": total,
                    "total_pages": total_pages,
                    "has_next": self.page.has_next(),
                    "has_prev": self.page.has_previous(),
                },
                "results": data,
            }
        )
