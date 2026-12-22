# -*- coding: utf-8 -*-

import logging
import os

from werkzeug.exceptions import Forbidden

from odoo import http, _
from odoo.exceptions import UserError
from odoo.http import request
from odoo.tools import BinaryBytes
from odoo.tools.mimetypes import guess_mimetype

_logger = logging.getLogger(__name__)

MAX_ATTACHMENT_MB = 10
IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.heic', '.heif', '.tif', '.tiff')
DOCUMENT_MIMETYPES = {
    '.pdf': ('application/pdf',),
    '.doc': ('application/msword', 'application/CDFV2', 'application/x-ole-storage'),
    '.docx': ('application/vnd.openxmlformats-officedocument.wordprocessingml.document',),
    '.txt': ('text/plain',),
}


class MaintenanceWebsiteRequest(http.Controller):

    def _check_internal_user(self):
        """The form lists employees and equipment: internal users only."""
        if not request.env.user._is_internal():
            raise Forbidden()

    def _search_records(self, model_name, domain=()):
        """Search with the access rights of the user, in all their companies
        (the website restricts the context to its own company). The domain on
        the company is needed for employees: internal users may read the public
        data of the employees of every company."""
        company_ids = request.env.user.company_ids.ids
        return request.env[model_name].with_context(allowed_company_ids=company_ids).search([
            ('company_id', 'in', company_ids + [False]), *domain,
        ])

    def _find_record(self, model_name, record_id):
        """Return the posted record, empty if it is not in the form's lists."""
        try:
            record_id = int(record_id)
        except (TypeError, ValueError):
            return request.env[model_name]
        return self._search_records(model_name, [('id', '=', record_id)])

    def _check_attachment(self, filename, content):
        """Return an error message, or False if the file is accepted. The type
        is read from the content: the browser and the name can't be trusted."""
        if len(content) > MAX_ATTACHMENT_MB * 1024 * 1024:
            return _('The attachment cannot be larger than %s MB.', MAX_ATTACHMENT_MB)
        extension = os.path.splitext(filename)[1].lower()
        mimetype = guess_mimetype(content)
        if extension in IMAGE_EXTENSIONS:
            accepted = mimetype.startswith('image/') and 'svg' not in mimetype
        else:
            accepted = mimetype in DOCUMENT_MIMETYPES.get(extension, ())
        return False if accepted else _('The attachment must be an image or a PDF, Word or text file.')

    @http.route('/maintenance/request', type='http', auth='user', website=True, sitemap=False)
    def maintenance_request_form(self, **kwargs):
        """Renderiza el formulario de solicitud de mantenimiento"""
        self._check_internal_user()
        # Obtener empleados, equipos y equipos de mantenimiento disponibles
        employees = self._search_records('hr.employee')
        equipments = self._search_records('maintenance.equipment')
        maintenance_teams = self._search_records('maintenance.team')
        
        values = {
            'employees': employees,
            'equipments': equipments,
            'maintenance_teams': maintenance_teams,
            'error': {},
            'error_message': [],
        }
        
        return request.render('maintenance_website_request.maintenance_request_form_template', values)

    @http.route('/maintenance/get_equipments', type='jsonrpc', auth='user', website=True)
    def get_equipments_by_team(self, team_id=None, **kwargs):
        """Obtiene equipos filtrados por equipo de mantenimiento"""
        self._check_internal_user()
        if not team_id:
            equipments = self._search_records('maintenance.equipment')
        else:
            team = self._find_record('maintenance.team', team_id)
            equipments = team and self._search_records('maintenance.equipment', [
                ('maintenance_team_id', '=', team.id)
            ])
        
        return [{
            'id': eq.id,
            'name': eq.name,
            'category': eq.category_id.name if eq.category_id else ''
        } for eq in equipments]

    @http.route('/maintenance/request/submit', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def maintenance_request_submit(self, **post):
        """Procesa el envío del formulario de solicitud de mantenimiento"""
        self._check_internal_user()
        error = {}
        error_message = []
        
        # Validación de campos requeridos
        required_fields = ['employee_id', 'maintenance_team_id', 'equipment_id', 'description']
        for field in required_fields:
            if not post.get(field):
                error[field] = 'missing'
        
        # Validación de descripción
        if post.get('description') and len(post.get('description').strip()) < 10:
            error['description'] = 'too_short'
            error_message.append(_('The description must have at least 10 characters.'))
        
        # Only accept records that the user may read
        employee = self._find_record('hr.employee', post.get('employee_id'))
        maintenance_team = self._find_record('maintenance.team', post.get('maintenance_team_id'))
        equipment = self._find_record('maintenance.equipment', post.get('equipment_id'))
        for field, record in (
            ('employee_id', employee),
            ('maintenance_team_id', maintenance_team),
            ('equipment_id', equipment),
        ):
            if field not in error and not record:
                error[field] = 'invalid'
        if 'invalid' in error.values():
            error_message.append(_('The selected employee, department or equipment is not valid.'))
        
        attachment_file = request.httprequest.files.get('attachment')
        file_content = b''
        if attachment_file and attachment_file.filename:
            file_content = attachment_file.read(MAX_ATTACHMENT_MB * 1024 * 1024 + 1)
            attachment_error = self._check_attachment(attachment_file.filename, file_content)
            if attachment_error:
                error['attachment'] = 'invalid_file'
                error_message.append(attachment_error)
        
        # Si hay errores, volver a mostrar el formulario con los errores
        if error:
            employees = self._search_records('hr.employee')
            equipments = self._search_records('maintenance.equipment')
            maintenance_teams = self._search_records('maintenance.team')
            
            values = {
                'employees': employees,
                'equipments': equipments,
                'maintenance_teams': maintenance_teams,
                'error': error,
                'error_message': error_message,
                'employee_id': post.get('employee_id'),
                'maintenance_team_id': post.get('maintenance_team_id'),
                'equipment_id': post.get('equipment_id'),
                'description': post.get('description'),
                'priority': post.get('priority', '2'),
            }
            
            return request.render('maintenance_website_request.maintenance_request_form_template', values)
        
        # Crear la solicitud de mantenimiento
        try:
            # Preparar valores para la solicitud
            vals = {
                'name': _('Website request - %s') % employee.name,
                'owner_user_id': employee.user_id.id if employee.user_id else False,
                'employee_id': employee.id,
                'maintenance_team_id': maintenance_team.id,
                'equipment_id': equipment.id,
                'description': post.get('description'),
                'maintenance_type': 'corrective',
                'schedule_date': request.env.cr.now(),
                'priority': post.get('priority', '2'),
            }
            
            # Usar la empresa del equipo si existe
            if equipment.company_id:
                vals['company_id'] = equipment.company_id.id
            
            # Crear la solicitud
            # sudo: users may only create their own requests, but here they can
            # ask on behalf of another employee. All the records in vals were
            # checked above with the rights of the user.
            # savepoint: leave the cursor usable to show the form again
            with request.env.cr.savepoint():
                maintenance_request = request.env['maintenance.request'].sudo().create(vals)
                if file_content:
                    # sudo: only on the request that was just created
                    request.env['ir.attachment'].sudo().create({
                        'name': attachment_file.filename,
                        'raw': BinaryBytes(file_content),
                        'res_model': 'maintenance.request',
                        'res_id': maintenance_request.id,
                        'type': 'binary',
                    })
            
            # Redirigir a página de confirmación
            return request.redirect('/maintenance/request/thanks?request_id=%s' % maintenance_request.id)
            
        except Exception as e:
            if isinstance(e, UserError):
                error_message.append(_('Error creating the request: %s') % str(e))
            else:
                _logger.exception("Maintenance request from the website failed")
                error_message.append(_('The request could not be created. Try again or contact the administrator.'))
            
            employees = self._search_records('hr.employee')
            equipments = self._search_records('maintenance.equipment')
            maintenance_teams = self._search_records('maintenance.team')
            
            values = {
                'employees': employees,
                'equipments': equipments,
                'maintenance_teams': maintenance_teams,
                'error': error,
                'error_message': error_message,
                'employee_id': post.get('employee_id'),
                'maintenance_team_id': post.get('maintenance_team_id'),
                'equipment_id': post.get('equipment_id'),
                'description': post.get('description'),
                'priority': post.get('priority', '2'),
            }
            
            return request.render('maintenance_website_request.maintenance_request_form_template', values)

    @http.route('/maintenance/request/thanks', type='http', auth='user', website=True)
    def maintenance_request_thanks(self, **kwargs):
        """Página de agradecimiento después de enviar la solicitud"""
        self._check_internal_user()
        request_id = kwargs.get('request_id')
        
        values = {
            'request_id': request_id,
        }
        
        return request.render('maintenance_website_request.maintenance_request_thanks_template', values)