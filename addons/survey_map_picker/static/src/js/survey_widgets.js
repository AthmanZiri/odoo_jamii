/** @odoo-module **/

import { publicWidget } from "@web/legacy/js/public/public_widget";

publicWidget.registry.JamiiSurveyGPS = publicWidget.Widget.extend({
    selector: '.js_question-wrapper.jamii_gps_picker, .js_question-wrapper[data-css-custom-class="jamii_gps_picker"]',

    start: function () {
        this._initMap();
        return this._super.apply(this, arguments);
    },

    _initMap: function () {
        var $container = this.$el;
        if ($container.data('map-initialized')) return;
        $container.data('map-initialized', true);

        console.log("Initializing Jamii GPS Picker for question", $container.attr('id'));

        var $input = $container.find('input');
        $input.hide();

        var $mapDiv = $('<div style="height: 300px; width: 100%; margin-top: 10px; border-radius: 8px;"></div>');
        $container.append($mapDiv);

        if (typeof L === 'undefined') {
            $('head').append('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />');
            $.getScript('https://unpkg.com/leaflet@1.9.4/dist/leaflet.js', () => {
                this._setupLeaflet($mapDiv[0], $input);
            });
        } else {
            this._setupLeaflet($mapDiv[0], $input);
        }
    },

    _setupLeaflet: function (element, $input) {
        var defaultLat = -1.286389; // Default to Nairobi if nothing else
        var defaultLong = 36.817223;

        if ($input.val()) {
            var parts = $input.val().split(',');
            if (parts.length === 2) {
                defaultLat = parseFloat(parts[0]);
                defaultLong = parseFloat(parts[1]);
            }
        }

        var map = L.map(element).setView([defaultLat, defaultLong], 13);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);

        var marker = L.marker([defaultLat, defaultLong], { draggable: true }).addTo(map);

        marker.on('dragend', function (e) {
            var latlng = e.target.getLatLng();
            $input.val(latlng.lat.toFixed(6) + ',' + latlng.lng.toFixed(6));
        });

        map.on('click', function (e) {
            marker.setLatLng(e.latlng);
            $input.val(e.latlng.lat.toFixed(6) + ',' + e.latlng.lng.toFixed(6));
        });
    }
});

publicWidget.registry.JamiiSurveyMembers = publicWidget.Widget.extend({
    selector: '.js_question-wrapper.jamii_members_table, .js_question-wrapper[data-css-custom-class="jamii_members_table"]',
    events: {
        'click .js_add_member': '_onAddMember',
        'click .js_remove_member': '_onRemoveMember',
        'input .js_member_input': '_onMemberInput',
    },

    start: function () {
        this._initTable();
        return this._super.apply(this, arguments);
    },

    _initTable: function () {
        var $container = this.$el;
        if ($container.data('table-initialized')) return;
        $container.data('table-initialized', true);

        console.log("Initializing Jamii Members Table for question", $container.attr('id'));

        var $textarea = $container.find('textarea');
        $textarea.hide();

        var tableHtml = `
            <div class="jamii_members_wrapper mt-3">
                <table class="table table-bordered table-sm jamii_members_table_ui">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>ID Number</th>
                            <th>Mobile Number</th>
                            <th style="width: 50px;"></th>
                        </tr>
                    </thead>
                    <tbody></tbody>
                </table>
                <button type="button" class="btn btn-secondary btn-sm js_add_member">
                    <i class="fa fa-plus"></i> Add Member
                </button>
            </div>
        `;
        $container.append(tableHtml);
        this.$tbody = $container.find('tbody');

        var currentData = [];
        try {
            currentData = JSON.parse($textarea.val() || '[]');
        } catch (e) {
            console.error("Failed to parse initial members data", e);
        }

        if (currentData.length > 0) {
            currentData.forEach(member => this._addMemberRow(member));
        } else {
            this._addMemberRow();
        }
    },

    _addMemberRow: function (data) {
        data = data || { name: '', id: '', mobile: '' };
        var rowHtml = `
            <tr>
                <td><input type="text" class="form-control form-control-sm js_member_input" data-field="name" value="${data.name}" placeholder="Full Name"/></td>
                <td><input type="text" class="form-control form-control-sm js_member_input" data-field="id" value="${data.id}" placeholder="ID/Passport"/></td>
                <td><input type="text" class="form-control form-control-sm js_member_input" data-field="mobile" value="${data.mobile}" placeholder="07..."/></td>
                <td class="text-center align-middle">
                    <button type="button" class="btn btn-link btn-sm text-danger js_remove_member">
                        <i class="fa fa-trash"></i>
                    </button>
                </td>
            </tr>
        `;
        this.$tbody.append(rowHtml);
        this._updateMembersData();
    },

    _onAddMember: function (e) {
        e.preventDefault();
        this._addMemberRow();
    },

    _onRemoveMember: function (e) {
        e.preventDefault();
        $(e.currentTarget).closest('tr').remove();
        this._updateMembersData();
    },

    _onMemberInput: function () {
        this._updateMembersData();
    },

    _updateMembersData: function () {
        var members = [];
        this.$tbody.find('tr').each(function () {
            var $row = $(this);
            var member = {
                name: $row.find('[data-field="name"]').val(),
                id: $row.find('[data-field="id"]').val(),
                mobile: $row.find('[data-field="mobile"]').val(),
            };
            if (member.name || member.id || member.mobile) {
                members.push(member);
            }
        });
        this.$el.find('textarea').val(JSON.stringify(members));
    }
});
