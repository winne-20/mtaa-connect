from django.conf import settings
from django.db import models
from django.utils import timezone

from services.models import Service


class Order(models.Model):
    """
    Order life cycle:

        PENDING ──(provider accepts)──> ACCEPTED (provider on the way)
           │                               │
           │ provider rejects              │ provider arrives
           │ or customer cancels           ▼
           ▼                            ON_SITE
        REJECTED / CANCELLED               │ customer AND provider both confirm
                                           ▼
                                        COMPLETED
    """

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted - provider on the way'
        ON_SITE = 'on_site', 'Provider on site'
        COMPLETED = 'completed', 'Completed'
        REJECTED = 'rejected', 'Rejected by provider'
        CANCELLED = 'cancelled', 'Cancelled by customer'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders'
    )
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_orders'
    )
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name='orders')

    quantity = models.PositiveIntegerField(default=1)
    # Price is copied from the service when the order is made, so later price
    # changes by the provider don't change old orders.
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    address = models.CharField(max_length=255, help_text='Where the service should be delivered')
    notes = models.TextField(blank=True)

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    customer_confirmed = models.BooleanField(default=False)
    provider_confirmed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    arrived_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.pk} - {self.service.title} ({self.status})'

    # ------------------------------------------------------------------
    # Status changes. Each one checks the order is in the right state first
    # and raises ValueError with a friendly message if it isn't.
    # ------------------------------------------------------------------

    def _require_status(self, *allowed):
        if self.status not in allowed:
            raise ValueError(
                f'This order is "{self.get_status_display()}" and cannot be changed this way.'
            )

    def accept(self):
        """Provider accepts -> they are on their way."""
        self._require_status(self.Status.PENDING)
        self.status = self.Status.ACCEPTED
        self.accepted_at = timezone.now()
        self.save()

    def reject(self):
        """Provider declines the order."""
        self._require_status(self.Status.PENDING)
        self.status = self.Status.REJECTED
        self.save()

    def cancel(self):
        """Customer cancels before the provider has accepted."""
        self._require_status(self.Status.PENDING)
        self.status = self.Status.CANCELLED
        self.save()

    def arrive(self):
        """Provider has reached the customer."""
        self._require_status(self.Status.ACCEPTED)
        self.status = self.Status.ON_SITE
        self.arrived_at = timezone.now()
        self.save()

    def confirm_completed(self, user):
        """
        Customer and provider each confirm the job is done.
        The order only becomes COMPLETED once both have confirmed.
        """
        self._require_status(self.Status.ON_SITE)
        if user == self.customer:
            self.customer_confirmed = True
        elif user == self.provider:
            self.provider_confirmed = True

        if self.customer_confirmed and self.provider_confirmed:
            self.status = self.Status.COMPLETED
            self.completed_at = timezone.now()
        self.save()
