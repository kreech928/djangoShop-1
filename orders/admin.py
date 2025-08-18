from django.contrib import admin
from django.http import HttpResponse
import csv
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    autocomplete_fields = ['product']
    readonly_fields = ('line_total',)

    def line_total(self, obj):
        if obj.id:
            return f"{obj.get_cost():.2f} zł"
        return "-"
    line_total.short_description = "Total items"


@admin.action(description="Set as PAID")
def mark_paid(modeladmin, request, queryset):
    queryset.update(status='paid')

@admin.action(description="Set as SENT")
def mark_shipped(modeladmin, request, queryset):
    queryset.update(status='shipped')

@admin.action(description="Export to CSV")
def export_orders_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=orders.csv'
    writer = csv.writer(response)
    writer.writerow([
        'ID', 'User', 'Name', 'Last name', 'E-mail',
        'Address', 'Post Code', 'City', 'Status', 'Data', 'Sum'
    ])
    for o in queryset.select_related('user'):
        writer.writerow([
            o.id,
            o.user.username if o.user else '',
            o.first_name, o.last_name, o.email,
            o.address, o.postal_code, o.city,
            o.get_status_display(), o.created.isoformat(),
            f"{o.get_total_cost():.2f}"
        ])
    return response

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'created', 'status', 'customer', 'city', 'total_cost'
    )
    list_display_links = ('id', 'created')
    list_filter = ('status', 'created', 'city')
    search_fields = ('id', 'first_name', 'last_name', 'email', 'address', 'city', 'postal_code')
    date_hierarchy = 'created'
    inlines = [OrderItemInline]
    readonly_fields = ('created', 'order_total_preview')
    actions = [mark_paid, mark_shipped, export_orders_csv]
    ordering = ('-created',)

    fieldsets = (
        ("Client", {
            'fields': ('user', 'first_name', 'last_name', 'email')
        }),
        ("Address", {
            'fields': ('address', 'postal_code', 'city')
        }),
        ("Order", {
            'fields': ('status', 'created', 'order_total_preview')
        }),
    )

    def customer(self, obj):
        base = f"{obj.first_name} {obj.last_name}".strip()
        if obj.user:
            return f"{base} ({obj.user.username})"
        return base
    customer.short_description = "Client"

    def total_cost(self, obj):
        return f"{obj.get_total_cost():.2f} zł"
    total_cost.short_description = "Total cost"

    def order_total_preview(self, obj):
        return self.total_cost(obj)
    order_total_preview.short_description = "Order total"
