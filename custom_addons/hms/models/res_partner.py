from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ResPartner(models.Model):
    _inherit = 'res.partner'

    related_patient_id = fields.Many2one('hms.patient', string="Related Patient")
    vat = fields.Char(string="Tax ID", required=True)

    @api.constrains('related_patient_id')
    def _check_customer_patient_email(self):
        for record in self:
            if record.related_patient_id and record.related_patient_id.email:
                duplicate = self.env['res.partner'].search([
                    ('related_patient_id.email', '=', record.related_patient_id.email),
                    ('id', '!=', record.id)
                ])
                if duplicate:
                    raise ValidationError("This patient's email is already assigned to another customer.")

    def unlink(self):
        for record in self:
            if record.related_patient_id:
                raise ValidationError("You cannot delete a customer linked to a patient.")
        return super(ResPartner, self).unlink()