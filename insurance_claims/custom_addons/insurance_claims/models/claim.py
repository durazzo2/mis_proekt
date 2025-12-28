from odoo import models, fields, api


class InsuranceClaim(models.Model):
    _name = "insurance.claim"
    _description = "Insurance Claim"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(string="Claim Reference", required=True, copy=False, default="New")
    customer_id = fields.Many2one("res.partner", string="Customer", required=True)
    policy_number = fields.Char(string="Policy Number")
    date_reported = fields.Date(string="Date Reported", default=fields.Date.context_today)
    damage_description = fields.Text(string="Damage Description")

    amount_claimed = fields.Monetary(string="Amount Claimed", currency_field="currency_id")
    amount_approved = fields.Monetary(string="Amount Approved", currency_field="currency_id")

    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id
    )

    state = fields.Selection(
        [
            ("draft", "Reported"),
            ("under_review", "Under Review"),
            ("waiting_docs", "Waiting Documents"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
            ("paid", "Paid"),
        ],
        string="Status",
        default="draft",
        tracking=True,
    )

    document_count = fields.Integer(compute="_compute_document_count")

    def _compute_document_count(self):
        for rec in self:
            rec.document_count = self.env["documents.document"].search_count([
                ("res_model", "=", "insurance.claim"),
                ("res_id", "=", rec.id),
            ])

    def action_submit_review(self):
        self.state = "under_review"

    def action_request_docs(self):
        self.state = "waiting_docs"

    def action_approve(self):
        self.state = "approved"

    def action_reject(self):
        self.state = "rejected"

    def action_mark_paid(self):
        self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": self.customer_id.id,
            "invoice_line_ids": [(0, 0, {
                "name": "Insurance Claim Payment",
                "quantity": 1,
                "price_unit": self.amount_approved,
            })],
        }).action_post()

        self.state = "paid"
