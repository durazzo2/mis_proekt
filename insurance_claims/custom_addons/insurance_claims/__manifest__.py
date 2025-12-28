{
    "name": "Insurance Claims Management",
    "version": "17.0.1.0.0",
    "summary": "Управување со пријави на штети во осигурување",
    "category": "Services",
    "author": "Student",
    "depends": [
        "base",
        "contacts",
        "documents",
        "account",
        "mail",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/claim_views.xml",
    ],
    "installable": True,
    "application": True,
}
