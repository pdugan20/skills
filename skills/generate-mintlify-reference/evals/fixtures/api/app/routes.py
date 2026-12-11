"""Application routes. scripts/export_openapi.py builds openapi.yaml from this table."""

ROUTES = [
    {"method": "get", "path": "/projects", "summary": "List projects", "tag": "Projects"},
    {"method": "post", "path": "/projects", "summary": "Create a project", "tag": "Projects"},
    {"method": "get", "path": "/projects/{project_id}", "summary": "Get a project", "tag": "Projects"},
    {"method": "get", "path": "/members", "summary": "List members", "tag": "Members"},
]
