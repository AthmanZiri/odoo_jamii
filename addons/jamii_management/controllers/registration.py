from odoo import http
from odoo.http import request
import json
import logging

_logger = logging.getLogger(__name__)

class JamiiRegistration(http.Controller):

    @http.route(['/jamii/register'], type='http', auth="public", website=True)
    def registration_form(self, **post):
        locations = request.env['jamii.location'].sudo().search([])
        criteria = request.env['jamii.score.criteria'].sudo().search([])
        return request.render("jamii_management.registration_form", {
            'locations': locations,
            'criteria': criteria,
        })

    @http.route(['/jamii/register/submit'], type='http', auth="public", methods=['POST'], website=True, csrf=True)
    def registration_submit(self, **post):
        # 1. Create Partner (Head of Household)
        partner = request.env['res.partner'].sudo().create({
            'name': post.get('head_name'),
            'phone': post.get('phone'),
            'email': post.get('email'),
            'id_number': post.get('head_id'),
            'is_household_head': True,
        })

        # 2. Create Household
        household = request.env['jamii.household'].sudo().create({
            'name': post.get('name'),
            'head_partner_id': partner.id,
            'location_id': int(post.get('location_id')) if post.get('location_id') else False,
            'state': 'draft',
        })

        # Link Partner to Household
        partner.sudo().write({'jamii_household_id': household.id})

        # 3. Create Family Members
        member_names = request.httprequest.form.getlist('member_names[]')
        member_ids = request.httprequest.form.getlist('member_ids[]')
        member_phones = request.httprequest.form.getlist('member_phones[]')
        member_relations = request.httprequest.form.getlist('member_relations[]')

        for i in range(len(member_names)):
            if member_names[i]:
                request.env['res.partner'].sudo().create({
                    'name': member_names[i],
                    'id_number': member_ids[i] if i < len(member_ids) else '',
                    'phone': member_phones[i] if i < len(member_phones) else '',
                    'function': member_relations[i] if i < len(member_relations) else '',
                    'jamii_household_id': household.id,
                    'is_household_head': False,
                    'parent_id': partner.id, # Link to head as child/contact
                })

        # 4. Handle Assessments & Scoring
        total_score = 0
        assessment_answers = {} # Optional: store if we add a model for answers later
        
        # Criteria are submitted as criteria_{id} = option_id
        for key, value in post.items():
            if key.startswith('criteria_') and value:
                option = request.env['jamii.score.option'].sudo().browse(int(value))
                if option:
                    total_score += option.score

        # 5. Create Property Locations
        prop_names = request.httprequest.form.getlist('property_names[]')
        prop_lats = request.httprequest.form.getlist('property_lats[]')
        prop_longs = request.httprequest.form.getlist('property_longs[]')

        for i in range(len(prop_names)):
            if i < len(prop_lats) and i < len(prop_longs):
                request.env['jamii.household.property'].sudo().create({
                    'name': prop_names[i] or f'Property {i+1}',
                    'latitude': prop_lats[i],
                    'longitude': prop_longs[i],
                    'household_id': household.id,
                })

        # Finalize Household Score and Categorization
        household.sudo().write({'total_score': total_score})
        # Trigger recompute if not automatic
        household.sudo()._compute_grouping_category()

        return request.render("jamii_management.registration_success", {
            'name': partner.name,
            'household_name': household.name,
        })
