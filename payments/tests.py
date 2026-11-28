"""Payments tests — COD payment model, instalments, commission resolver."""
from decimal import Decimal
from django.test import TestCase

from accounts.factories import build_world
from orders.models import Order
from payments.models import (
    Payment, PaymentInstalment, CommissionRule, resolve_commission,
)


class PaymentModelTest(TestCase):

    def setUp(self):
        self.w = build_world()
        self.order = Order.objects.create(
            customer=self.w.customer_a,
            distributor=self.w.shop_a,
            subtotal=200,
            total_amount=200,
            address='123 Test St',
            phone='9000000001',
        )
        self.payment = Payment.objects.create(
            order=self.order,
            amount=Decimal('200'),
            payment_method='cod',
            status='pending',
        )

    def test_amount_outstanding_full(self):
        self.assertEqual(self.payment.amount_outstanding, Decimal('200'))

    def test_amount_outstanding_partial(self):
        self.payment.amount_collected = Decimal('80')
        self.assertEqual(self.payment.amount_outstanding, Decimal('120'))

    def test_is_fully_collected_false(self):
        self.assertFalse(self.payment.is_fully_collected)

    def test_is_fully_collected_true(self):
        self.payment.amount_collected = Decimal('200')
        self.assertTrue(self.payment.is_fully_collected)

    def test_payment_method_default_cod(self):
        self.assertEqual(self.payment.payment_method, 'cod')


class PaymentInstalmentTest(TestCase):

    def setUp(self):
        self.w = build_world()
        order = Order.objects.create(
            customer=self.w.customer_a, distributor=self.w.shop_a,
            subtotal=300, total_amount=300,
            address='Test', phone='9000000002',
        )
        self.payment = Payment.objects.create(
            order=order, amount=Decimal('300'), payment_method='cod',
        )

    def test_instalment_creates_and_links(self):
        inst = PaymentInstalment.objects.create(
            payment=self.payment, amount=Decimal('150'), collected_by='shop_user'
        )
        self.assertEqual(self.payment.instalments.count(), 1)
        self.assertEqual(inst.amount, Decimal('150'))


class CommissionRuleTest(TestCase):
    """resolve_commission() priority: product > supplier > overall."""

    def setUp(self):
        self.w = build_world()
        self.product = self.w.shared_product
        self.supplier = self.w.supplier

    def test_no_rule_returns_zero(self):
        rate, fixed, rule_type = resolve_commission(self.product, self.supplier, Decimal('100'))
        self.assertEqual(rate, 0)
        self.assertEqual(rule_type, 'no_rule')

    def test_overall_rule(self):
        CommissionRule.objects.create(rule_type='overall', rate=Decimal('10'), is_active=True)
        rate, _, rule_type = resolve_commission(self.product, self.supplier, Decimal('100'))
        self.assertEqual(rate, Decimal('10'))
        self.assertEqual(rule_type, 'overall')

    def test_supplier_rule_overrides_overall(self):
        CommissionRule.objects.create(rule_type='overall', rate=Decimal('10'), is_active=True)
        CommissionRule.objects.create(
            rule_type='supplier', supplier=self.supplier,
            rate=Decimal('15'), is_active=True
        )
        rate, _, rule_type = resolve_commission(self.product, self.supplier, Decimal('100'))
        self.assertEqual(rate, Decimal('15'))
        self.assertEqual(rule_type, 'supplier')

    def test_product_rule_overrides_supplier(self):
        CommissionRule.objects.create(
            rule_type='supplier', supplier=self.supplier, rate=Decimal('15'), is_active=True
        )
        CommissionRule.objects.create(
            rule_type='product', product=self.product, rate=Decimal('20'), is_active=True
        )
        rate, _, rule_type = resolve_commission(self.product, self.supplier, Decimal('100'))
        self.assertEqual(rate, Decimal('20'))
        self.assertEqual(rule_type, 'product')

    def test_inactive_rule_ignored(self):
        CommissionRule.objects.create(rule_type='overall', rate=Decimal('10'), is_active=False)
        rate, _, rule_type = resolve_commission(self.product, self.supplier, Decimal('100'))
        self.assertEqual(rule_type, 'no_rule')
