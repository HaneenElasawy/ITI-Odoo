import re
from datetime import date
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class HmsPatient(models.Model):
    _name = 'hms.patient'
    _description = 'Hospital Patient'

    first_name = fields.Char(string="First Name", required=True)
    last_name = fields.Char(string="Last Name", required=True)
    birth_date = fields.Date(string="Birth Date")
    age = fields.Integer(string="Age", compute="_compute_age", store=True)
    email = fields.Char(string="Email")
    pcr_test = fields.Boolean(string="PCR Test")
    cr_ratio = fields.Float(string="CR Ratio")
    state = fields.Selection([
        ('undetermined', 'Undetermined'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('serious', 'Serious')
    ], string="Status", default="undetermined")

    department_id = fields.Many2one('hms.department', string="Department")
    department_capacity = fields.Integer(string="Department Capacity", related="department_id.capacity", store=True)
    doctor_ids = fields.Many2many('hms.doctors', string="Doctors")
    history_ids = fields.One2many('hms.patient.history', 'patient_id', string="History Log")

    _sql_constraints = [
        ('unique_patient_email', 'UNIQUE(email)', 'The email address must be unique for each patient!')
    ]

    @api.depends('birth_date')
    def _compute_age(self):
        for record in self:
            if record.birth_date:
                today = date.today()
                record.age = today.year - record.birth_date.year - ((today.month, today.day) < (record.birth_date.month, record.birth_date.day))
            else:
                record.age = 0

    @api.constrains('email')
    def _check_email_validity(self):
        for record in self:
            if record.email:
                email_regex = r'^[\w\.-]+@[\w\.-]+\.com$'
                if not re.match(email_regex, record.email):
                    raise ValidationError("Please enter a valid email address (e.g., example@domain.com).")

    @api.constrains('department_id')
    def _check_department_opened(self):
        for record in self:
            if record.department_id and not record.department_id.is_opened:
                raise ValidationError("You cannot assign a patient to a closed department.")

    @api.constrains('pcr_test', 'cr_ratio')
    def _check_pcr_cr_ratio(self):
        for record in self:
            if record.pcr_test and not record.cr_ratio:
                raise ValidationError("CR Ratio is mandatory when PCR Test is checked.")

    @api.onchange('age')
    def _onchange_age(self):
        if self.age and self.age < 30:
            self.pcr_test = True
            return {'warning': {'title': 'Age Warning', 'message': 'PCR Test has been automatically checked because the age is under 30.'}}

    @api.model
    def create(self, vals):
        record = super(HmsPatient, self).create(vals)
        state = vals.get('state', 'undetermined')
        self.env['hms.patient.history'].create({
            'patient_id': record.id,
            'description': f"State changed to {state.upper()}"
        })
        return record

    def write(self, vals):
        if 'state' in vals:
            for record in self:
                self.env['hms.patient.history'].create({
                    'patient_id': record.id,
                    'description': f"State changed to {vals['state'].upper()}"
                })
        return super(HmsPatient, self).write(vals)


class HmsPatientHistory(models.Model):
    _name = 'hms.patient.history'
    _description = 'Patient Status History'

    patient_id = fields.Many2one('hms.patient', string="Patient", ondelete='cascade')
    description = fields.Char(string="Description")