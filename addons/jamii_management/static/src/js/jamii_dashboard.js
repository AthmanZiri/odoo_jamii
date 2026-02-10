/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class JamiiContributionDashboard extends Component {
    static template = "jamii_management.ContributionDashboard";

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            summary: {
                totalTarget: 0,
                totalCollected: 0,
                completionRate: 0,
                householdCount: 0
            },
            categories: [],
            lastUpdated: new Date().toLocaleTimeString()
        });

        onWillStart(async () => {
            await this._loadData();
        });
    }

    async _loadData() {
        const households = await this.orm.searchRead("jamii.household", [], ["grouping_category", "contribution_target", "total_contributed"]);

        const summary = {
            totalTarget: 0,
            totalCollected: 0,
            householdCount: households.length
        };

        const catsMap = {
            vulnerable: { name: 'Vulnerable', target: 0, actual: 0 },
            middle: { name: 'Middle Income', target: 0, actual: 0 },
            founding: { name: 'Founding Families', target: 0, actual: 0 },
            institution: { name: 'Institutions', target: 0, actual: 0 }
        };

        households.forEach(h => {
            summary.totalTarget += h.contribution_target || 0;
            summary.totalCollected += h.total_contributed || 0;

            if (h.grouping_category && catsMap[h.grouping_category]) {
                catsMap[h.grouping_category].target += h.contribution_target || 0;
                catsMap[h.grouping_category].actual += h.total_contributed || 0;
            }
        });

        this.state.summary = {
            ...summary,
            completionRate: summary.totalTarget > 0 ? (summary.totalCollected / summary.totalTarget) * 100 : 0
        };

        this.state.categories = Object.entries(catsMap).map(([id, data]) => ({
            id,
            ...data,
            rate: data.target > 0 ? (data.actual / data.target) * 100 : 0
        }));
    }
}

registry.category("actions").add("jamii_management.contribution_dashboard", JamiiContributionDashboard);
