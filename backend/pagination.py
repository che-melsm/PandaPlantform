from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """全站统一分页：默认10条，允许通过 page_size 参数调整，最大1000。"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 1000


