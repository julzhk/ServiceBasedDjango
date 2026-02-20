from django.db import models


class SchemaRegistry(models.Model):
    name = models.CharField(max_length=255)
    namespace = models.CharField(max_length=255, blank=True, default='')
    version = models.IntegerField(default=0)
    avro_schema = models.JSONField()

    class Meta:
        unique_together = ('name', 'version')

    def __str__(self):
        return f'{self.name} v{self.version}'
