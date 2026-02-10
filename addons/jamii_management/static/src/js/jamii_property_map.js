/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onMounted, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class JamiiPropertyMap extends Component {
    static template = "jamii_management.PropertyMap";

    setup() {
        this.orm = useService("orm");
        this.mapRef = useRef("map");

        onMounted(() => {
            this._initMap();
        });
    }

    async _initMap() {
        // Mikindani Center
        const defaultLat = -4.0050;
        const defaultLong = 39.6250;

        this.map = L.map(this.mapRef.el).setView([defaultLat, defaultLong], 15);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(this.map);

        await this._loadMarkers();
    }

    async _loadMarkers() {
        const properties = await this.orm.searchRead("jamii.household.property", [], ["latitude", "longitude", "name", "household_id"]);

        properties.forEach(prop => {
            if (prop.latitude && prop.longitude) {
                const lat = parseFloat(prop.latitude);
                const lng = parseFloat(prop.longitude);

                const marker = L.marker([lat, lng]).addTo(this.map);

                // Fetch full household details for the popup
                const householdName = prop.household_id[1] || "Unknown";

                const popupContent = `
                    <div class="p-2">
                        <h6 class="fw-bold mb-1 text-primary">${householdName}</h6>
                        <p class="small mb-2 text-muted">Property: ${prop.name}</p>
                        <hr class="my-2"/>
                        <button class="btn btn-sm btn-outline-primary w-100 js_view_household" data-id="${prop.household_id[0]}">
                            View Details
                        </button>
                    </div>
                `;

                marker.bindPopup(popupContent);
            }
        });
    }
}

registry.category("actions").add("jamii_management.property_map", JamiiPropertyMap);
