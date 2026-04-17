import factory    
from faker import Faker   
from pytest_factoryboy import register 

from deps_core.domain.entities import BboxModel, WordBoxModel, TextLineModel

fake = Faker()


@register
class BboxFactory(factory.Factory):  
    class Meta:
        model = BboxModel

    x = factory.Faker("pyfloat", min_value=0, max_value=1)
    y = factory.Faker("pyfloat", min_value=0, max_value=1)
    w = factory.Faker("pyfloat", min_value=0, max_value=1)
    h = factory.Faker("pyfloat", min_value=0, max_value=1)


@register
class WordBoxFactory(factory.Factory):   
    class Meta:
        model = WordBoxModel

    content = factory.Faker("word")                                    
    bbox = factory.SubFactory(BboxFactory)
    confidence = factory.Faker("pyfloat", min_value=0, max_value=1)


@register
class TextLineFactory(factory.Factory):   
    class Meta:
        model = TextLineModel

    id = factory.LazyFunction(lambda: fake.pyint())
    word_boxes = factory.LazyFunction(lambda: [WordBoxFactory() for _ in range(2)])
