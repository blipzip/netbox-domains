from extras.ui.panels import CustomFieldsPanel, TagsPanel
from netbox.ui import actions, attrs, layout, panels
from netbox.views import generic
from utilities.query import count_related
from utilities.views import GetRelatedModelsMixin, register_model_view

from . import filtersets, forms, tables
from .models import Domain, Registrar

#
# Registrars
#


@register_model_view(Registrar, 'list', path='', detail=False)
class RegistrarListView(generic.ObjectListView):
    queryset = Registrar.objects.annotate(domain_count=count_related(Domain, 'registrar'))
    filterset = filtersets.RegistrarFilterSet
    filterset_form = forms.RegistrarFilterForm
    table = tables.RegistrarTable


@register_model_view(Registrar)
class RegistrarView(GetRelatedModelsMixin, generic.ObjectView):
    queryset = Registrar.objects.all()
    template_name = 'generic/object.html'
    layout = layout.SimpleLayout(
        left_panels=[panels.OrganizationalObjectPanel(), TagsPanel()],
        right_panels=[panels.RelatedObjectsPanel(), CustomFieldsPanel(), panels.CommentsPanel()],
        bottom_panels=[
            panels.ObjectsTablePanel(
                model='netbox_domains.Domain',
                filters={'registrar_id': lambda ctx: ctx['object'].pk},
                exclude_columns=['registrar'],
                actions=[
                    actions.AddObject(
                        'netbox_domains.Domain', url_params={'registrar': lambda ctx: ctx['object'].pk},
                    ),
                ],
            ),
        ],
    )

    def get_extra_context(self, request, instance):
        return {'related_models': self.get_related_models(request, instance)}


@register_model_view(Registrar, 'add', detail=False)
@register_model_view(Registrar, 'edit')
class RegistrarEditView(generic.ObjectEditView):
    queryset = Registrar.objects.all()
    form = forms.RegistrarForm


@register_model_view(Registrar, 'delete')
class RegistrarDeleteView(generic.ObjectDeleteView):
    queryset = Registrar.objects.all()


@register_model_view(Registrar, 'bulk_import', path='import', detail=False)
class RegistrarBulkImportView(generic.BulkImportView):
    queryset = Registrar.objects.all()
    model_form = forms.RegistrarImportForm


@register_model_view(Registrar, 'bulk_edit', path='edit', detail=False)
class RegistrarBulkEditView(generic.BulkEditView):
    queryset = Registrar.objects.annotate(domain_count=count_related(Domain, 'registrar'))
    filterset = filtersets.RegistrarFilterSet
    table = tables.RegistrarTable
    form = forms.RegistrarBulkEditForm


@register_model_view(Registrar, 'bulk_rename', path='rename', detail=False)
class RegistrarBulkRenameView(generic.BulkRenameView):
    queryset = Registrar.objects.all()
    filterset = filtersets.RegistrarFilterSet


@register_model_view(Registrar, 'bulk_delete', path='delete', detail=False)
class RegistrarBulkDeleteView(generic.BulkDeleteView):
    queryset = Registrar.objects.annotate(domain_count=count_related(Domain, 'registrar'))
    filterset = filtersets.RegistrarFilterSet
    table = tables.RegistrarTable


#
# Domains
#


class DomainPanel(panels.ObjectAttributesPanel):
    name = attrs.TextAttr('name', style='font-monospace')
    status = attrs.ChoiceAttr('status')
    registrar = attrs.RelatedObjectAttr('registrar', linkify=True)
    tenant = attrs.RelatedObjectAttr('tenant', linkify=True, grouped_by='group')


@register_model_view(Domain, 'list', path='', detail=False)
class DomainListView(generic.ObjectListView):
    queryset = Domain.objects.select_related('registrar', 'tenant')
    filterset = filtersets.DomainFilterSet
    filterset_form = forms.DomainFilterForm
    table = tables.DomainTable


@register_model_view(Domain)
class DomainView(generic.ObjectView):
    queryset = Domain.objects.all()
    template_name = 'generic/object.html'
    layout = layout.Layout(
        layout.Row(
            layout.Column(DomainPanel(), TagsPanel()),
            layout.Column(CustomFieldsPanel()),
        ),
    )


@register_model_view(Domain, 'add', detail=False)
@register_model_view(Domain, 'edit')
class DomainEditView(generic.ObjectEditView):
    queryset = Domain.objects.all()
    form = forms.DomainForm


@register_model_view(Domain, 'delete')
class DomainDeleteView(generic.ObjectDeleteView):
    queryset = Domain.objects.all()


@register_model_view(Domain, 'bulk_import', path='import', detail=False)
class DomainBulkImportView(generic.BulkImportView):
    queryset = Domain.objects.all()
    model_form = forms.DomainImportForm


@register_model_view(Domain, 'bulk_edit', path='edit', detail=False)
class DomainBulkEditView(generic.BulkEditView):
    queryset = Domain.objects.select_related('registrar', 'tenant')
    filterset = filtersets.DomainFilterSet
    table = tables.DomainTable
    form = forms.DomainBulkEditForm


@register_model_view(Domain, 'bulk_delete', path='delete', detail=False)
class DomainBulkDeleteView(generic.BulkDeleteView):
    queryset = Domain.objects.select_related('registrar', 'tenant')
    filterset = filtersets.DomainFilterSet
    table = tables.DomainTable
