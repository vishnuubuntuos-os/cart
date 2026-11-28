"""Cart tests — floor price enforcement, add/update/remove, guest cart."""
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse

from accounts.factories import build_world, login_as, make_shared_product
from cart.models import Cart
from cart.session_cart import get_guest_cart


class CartFloorPriceTest(TestCase):
    """Cart.subtotal() and unit_price() must never go below the stockist floor."""

    def setUp(self):
        self.w = build_world()
        self.variant = self.w.shared_variant

    def test_subtotal_uses_floor_when_dist_price_below_floor(self):
        """If distributor sells below cost, subtotal raises to floor."""
        from distributors.models import DistributorVariantPrice
        from stockist.models import get_stockist_price, stockist_for
        stockist = stockist_for(self.w.shop_a)
        floor, _ = get_stockist_price(
            self.variant.product, self.variant, stockist, enterprise=self.w.shop_a
        )
        # Set distributor price below floor
        DistributorVariantPrice.objects.create(
            distributor=self.w.shop_a,
            variant=self.variant,
            selling_price=max(Decimal('1'), floor - Decimal('10')),
            base_price=floor,
        )
        cart = Cart.objects.create(
            customer=self.w.customer_a, variant=self.variant, quantity=2
        )
        unit = cart.unit_price(distributor=self.w.shop_a)
        self.assertGreaterEqual(unit, floor, 'unit_price must not go below floor')

    def test_subtotal_uses_dist_price_when_above_floor(self):
        """When distributor price is above floor, that price is used."""
        from distributors.models import DistributorVariantPrice
        from stockist.models import get_stockist_price, stockist_for
        stockist = stockist_for(self.w.shop_a)
        floor, _ = get_stockist_price(
            self.variant.product, self.variant, stockist, enterprise=self.w.shop_a
        )
        above_floor = floor + Decimal('50')
        DistributorVariantPrice.objects.create(
            distributor=self.w.shop_a,
            variant=self.variant,
            selling_price=above_floor,
            base_price=floor,
        )
        cart = Cart.objects.create(
            customer=self.w.customer_a, variant=self.variant, quantity=3
        )
        unit = cart.unit_price(distributor=self.w.shop_a)
        self.assertEqual(unit, above_floor)
        self.assertEqual(cart.subtotal(distributor=self.w.shop_a), above_floor * 3)


class CartViewTest(TestCase):
    """Add, update, remove via the cart views."""

    def setUp(self):
        self.w = build_world()
        login_as(self.client, self.w.customer_a)

    def test_add_to_cart(self):
        response = self.client.post(
            reverse('cart:add', args=[self.w.shared_variant.pk]),
            {'quantity': 2},
        )
        self.assertIn(response.status_code, [200, 302])
        self.assertTrue(Cart.objects.filter(
            customer=self.w.customer_a, variant=self.w.shared_variant
        ).exists())

    def test_remove_from_cart(self):
        cart = Cart.objects.create(
            customer=self.w.customer_a, variant=self.w.shared_variant, quantity=1
        )
        self.client.post(reverse('cart:remove', args=[cart.pk]))
        self.assertFalse(Cart.objects.filter(pk=cart.pk).exists())

    def test_update_cart_quantity(self):
        cart = Cart.objects.create(
            customer=self.w.customer_a, variant=self.w.shared_variant, quantity=1
        )
        self.client.post(reverse('cart:update', args=[cart.pk]), {'quantity': 4})
        cart.refresh_from_db()
        self.assertEqual(cart.quantity, 4)

    def test_unauthenticated_add_uses_session(self):
        self.client.logout()
        self.client.post(
            reverse('cart:add', args=[self.w.shared_variant.pk]),
            {'quantity': 1},
        )
        guest = get_guest_cart(self.client)
        self.assertIn(str(self.w.shared_variant.pk), guest)


class GuestCartTest(TestCase):
    """Guest (session) cart operations."""

    def setUp(self):
        self.w = build_world()

    def test_guest_add_and_count(self):
        from cart.session_cart import guest_add, guest_cart_count
        request = self.client.get('/').wsgi_request
        guest_add(request, self.w.shared_variant.pk, qty=2)
        self.assertEqual(guest_cart_count(request), 1)

    def test_guest_remove(self):
        from cart.session_cart import guest_add, guest_remove, get_guest_cart
        request = self.client.get('/').wsgi_request
        guest_add(request, self.w.shared_variant.pk)
        guest_remove(request, self.w.shared_variant.pk)
        self.assertEqual(get_guest_cart(request), {})
