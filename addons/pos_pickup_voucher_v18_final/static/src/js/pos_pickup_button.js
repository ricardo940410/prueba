
/** @odoo-module **/
import { ProductScreen } from 'point_of_sale/app/screens/product_screen/product_screen';
import { PosComponent } from 'point_of_sale/app/components/pos_component/pos_component';
import { useService } from '@web/core/utils/hooks';
import { patch } from '@web/core/utils/patch';

patch(ProductScreen.prototype, 'pos_pickup_voucher_v18_final', {
    setup() {
        this._super(...arguments);
        this.orm = useService('orm');
    },
    async onClickPickup() {
        const warehouses = await this.orm.searchRead('stock.warehouse', [], ['name']);
        if (!warehouses || !warehouses.length) {
            await this.showPopup('ErrorPopup', { title: this.env._t('Sin almacenes'), body: this.env._t('No se encontraron sucursales/bodegas.') });
            return;
        }
        const list = warehouses.map(w => ({ id: w.id, label: w.name, item: w }));
        const { confirmed, payload } = await this.showPopup('SelectionPopup', { title: this.env._t('Selecciona sucursal/bodega para recoger'), list });
        if (!confirmed) return;
        const warehouse = payload.item;
        const { confirmed: cfPromise, payload: promise } = await this.showPopup('TextInputPopup', { title: this.env._t('Fecha compromiso (opcional)'), startingValue: '', placeholder: 'YYYY-MM-DD HH:MM' });
        const order = this.env.pos.get_order();
        order.set_is_pickup(true);
        order.set_pickup_warehouse_id(warehouse.id);
        if (cfPromise && promise) order.set_promise_date(promise);
        this.showScreen('PaymentScreen');
    },
});

import { Order } from 'point_of_sale/app/models/order';
const _super_export = Order.prototype.export_as_JSON;
Order.prototype.set_is_pickup = function (val) { this.is_pickup = !!val; };
Order.prototype.set_pickup_warehouse_id = function (id) { this.pickup_warehouse_id = id; };
Order.prototype.set_promise_date = function (val) { this.promise_date = val; };
Order.prototype.export_as_JSON = function () {
    const json = _super_export.apply(this, arguments);
    if (this.is_pickup) {
        json.is_pickup = true;
        json.pickup_warehouse_id = this.pickup_warehouse_id;
        if (this.promise_date) json.promise_date = this.promise_date;
    }
    return json;
};

export class PickupButton extends PosComponent { onClick() { this.trigger('pickup-click'); } }
PickupButton.template = 'pos_pickup_voucher_v18_final.PickupButton';

ProductScreen.addControlButton({
    component: PickupButton,
    condition() { return true; },
    position: ['before', 'SetCustomerButton'],
    events: { 'pickup-click': 'onClickPickup' },
});
