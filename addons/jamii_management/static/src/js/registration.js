/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.JamiiRegistrationForm = publicWidget.Widget.extend({
    selector: '.o_jamii_registration_form',
    events: {
        'click .js_add_member': '_onAddMember',
        'click .js_remove_row': '_onRemoveRow',
        'click .js_next_step': '_onNextStep',
        'click .js_prev_step': '_onPrevStep',
    },

    start: function () {
        this.currentStep = 1;
        this.totalSteps = 4;
        this.$form = this.$('#jamii_reg_form');
        this.$tbodyMembers = this.$('.js_members_table tbody');
        this.$tbodyProperties = this.$('.js_properties_table tbody');
        this.$progressBar = this.$('.progress-bar-inner');

        this._initMap();
        this._updateWizardUI();

        return this._super.apply(this, arguments);
    },

    _initMap: function () {
        var self = this;
        var $mapEl = this.$('#registration_map');
        if (!$mapEl.length) return;

        // Mikindani, Mombasa default
        var defaultLat = -4.0050;
        var defaultLong = 39.6250;

        this.map = L.map('registration_map').setView([defaultLat, defaultLong], 15);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(this.map);

        this.markers = [];

        this.map.on('click', function (e) {
            self._addPropertyRow(e.latlng.lat, e.latlng.lng);
        });

        // Refresh map size when step is shown
        this.$mapContainer = this.$('.wizard-step[data-step="3"]');
    },

    _onNextStep: function (e) {
        if (this._validateStep(this.currentStep)) {
            this.currentStep++;
            this._updateWizardUI();
            if (this.currentStep === 3) {
                setTimeout(() => this.map.invalidateSize(), 200);
            }
        }
    },

    _onPrevStep: function (e) {
        this.currentStep--;
        this._updateWizardUI();
    },

    _validateStep: function (step) {
        var $stepEl = this.$(`.wizard-step[data-step="${step}"]`);
        var isValid = true;

        $stepEl.find('input[required], select[required]').each(function () {
            if (!$(this).val()) {
                $(this).addClass('is-invalid');
                isValid = false;
            } else {
                $(this).removeClass('is-invalid');
            }
        });

        // Special check for radio buttons in step 4
        if (step === 4) {
            $stepEl.find('.p-4.border').each(function () {
                if (!$(this).find('input[type="radio"]:checked').length) {
                    $(this).addClass('border-danger');
                    isValid = false;
                } else {
                    $(this).removeClass('border-danger');
                }
            });
        }

        if (!isValid) {
            alert("Please fill in all required fields. / Tafadhali jaza sehemu zote zinazohitajika.");
        }
        return isValid;
    },

    _updateWizardUI: function () {
        var self = this;
        // Update Steps Visibility
        this.$('.wizard-step').removeClass('active');
        this.$(`.wizard-step[data-step="${this.currentStep}"]`).addClass('active');

        // Update Progress Header
        this.$('.step-item').removeClass('active completed');
        this.$('.step-item').each(function () {
            var step = parseInt($(this).data('step'));
            if (step === self.currentStep) $(this).addClass('active');
            else if (step < self.currentStep) $(this).addClass('completed');
        });

        // Update Progress Bar
        var progress = (this.currentStep / this.totalSteps) * 100;
        this.$progressBar.css('width', progress + '%');

        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    _onAddMember: function (e) {
        e.preventDefault();
        var row = `
            <tr>
                <td><input type="text" name="member_names[]" class="form-control form-control-sm" required="1" placeholder="Name"/></td>
                <td><input type="text" name="member_ids[]" class="form-control form-control-sm" placeholder="ID Number"/></td>
                <td><input type="text" name="member_phones[]" class="form-control form-control-sm" placeholder="Phone"/></td>
                <td><input type="text" name="member_relations[]" class="form-control form-control-sm" placeholder="Relation"/></td>
                <td class="text-center align-middle">
                    <button type="button" class="btn btn-link btn-sm text-danger js_remove_row px-0"><i class="fa fa-trash"></i></button>
                </td>
            </tr>
        `;
        this.$tbodyMembers.append(row);
    },

    _addPropertyRow: function (lat, lng) {
        var marker = L.marker([lat, lng], { draggable: true }).addTo(this.map);
        this.markers.push(marker);

        var index = this.markers.length - 1;
        var rowHtml = `
            <tr data-index="${index}">
                <td><input type="text" name="property_names[]" class="form-control form-control-sm" value="Property ${this.markers.length}"/></td>
                <td><input type="text" name="property_lats[]" class="form-control form-control-sm" value="${lat.toFixed(6)}" readonly="1"/></td>
                <td><input type="text" name="property_longs[]" class="form-control form-control-sm" value="${lng.toFixed(6)}" readonly="1"/></td>
                <td class="text-center align-middle">
                    <button type="button" class="btn btn-link btn-sm text-danger js_remove_row px-0" data-type="property"><i class="fa fa-trash"></i></button>
                </td>
            </tr>
        `;
        this.$tbodyProperties.append(rowHtml);

        marker.on('dragend', (e) => {
            var newPos = e.target.getLatLng();
            var $row = this.$tbodyProperties.find(`tr[data-index="${index}"]`);
            $row.find('input[name="property_lats[]"]').val(newPos.lat.toFixed(6));
            $row.find('input[name="property_longs[]"]').val(newPos.lng.toFixed(6));
        });
    },

    _onRemoveRow: function (e) {
        var $btn = $(e.currentTarget);
        var $row = $btn.closest('tr');
        if ($btn.data('type') === 'property') {
            var index = $row.data('index');
            if (this.markers[index]) {
                this.map.removeLayer(this.markers[index]);
            }
        }
        $row.remove();
    }
});
