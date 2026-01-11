from flask import request, current_app


def get_pagination_params():
    cfg = current_app.config
    default_page = cfg.get("DEFAULT_PAGE", 1)
    default_page_size = cfg.get("DEFAULT_PAGE_SIZE", 20)
    max_page_size = cfg.get("MAX_PAGE_SIZE", 100)

    try:
        page = int(request.args.get("page", default_page))
    except ValueError:
        page = default_page

    try:
        page_size = int(request.args.get("page_size", default_page_size))
    except ValueError:
        page_size = default_page_size

    page = max(page, 1)
    page_size = max(1, min(page_size, max_page_size))

    return page, page_size


def paginate_query(query, schema):
    page, page_size = get_pagination_params()
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    items = schema.dump(pagination.items, many=True)
    return {
        "items": items,
        "total": pagination.total,
        "page": pagination.page,
        "pages": pagination.pages,
        "page_size": pagination.per_page,
    }
