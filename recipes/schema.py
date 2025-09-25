import graphene
from graphene_django import DjangoObjectType
from graphene import relay
from graphene_django.filter import DjangoFilterConnectionField
from .models import Ingredient, Recipe
from .serializers import IngredientSerializer, RecipeSerializer

class IngredientNode(DjangoObjectType):
    class Meta:
        model = Ingredient
        interfaces = (relay.Node,)
        filter_fields = {
            'id': ['exact'],
            'name': ['exact', 'icontains', 'istartswith'],
        }

class RecipeNode(DjangoObjectType):
    ingredient_count = graphene.Int()

    class Meta:
        model = Recipe
        interfaces = (relay.Node,)
        filter_fields = {
            'id': ['exact'],
            'title': ['exact', 'icontains'],
        }

    def resolve_ingredient_count(self, info):
        return self.ingredients.count()

# Mutations using DRF serializers
class CreateIngredient(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        description = graphene.String()

    ingredient = graphene.Field(lambda: IngredientNode)

    @staticmethod
    def mutate(root, info, name, description=None):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        data = {'name': name, 'description': description}
        serializer = IngredientSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        ingredient = serializer.save()
        return CreateIngredient(ingredient=ingredient)

class UpdateIngredient(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        name = graphene.String()
        description = graphene.String()

    ingredient = graphene.Field(lambda: IngredientNode)

    @staticmethod
    def mutate(root, info, id, name=None, description=None):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            pk = relay.Node.from_global_id(id)[1]
            ing = Ingredient.objects.get(pk=pk)
        except Exception:
            raise Exception('Ingredient not found')
        data = {}
        if name is not None:
            data['name'] = name
        if description is not None:
            data['description'] = description
        serializer = IngredientSerializer(ing, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        ingredient = serializer.save()
        return UpdateIngredient(ingredient=ingredient)

class DeleteIngredient(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    @staticmethod
    def mutate(root, info, id):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            pk = relay.Node.from_global_id(id)[1]
            ing = Ingredient.objects.get(pk=pk)
        except Exception:
            raise Exception('Ingredient not found')
        ing.delete()
        return DeleteIngredient(ok=True)

class CreateRecipe(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String()
        ingredient_ids = graphene.List(graphene.ID)

    recipe = graphene.Field(lambda: RecipeNode)

    @staticmethod
    def mutate(root, info, title, description=None, ingredient_ids=None):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        data = {'title': title, 'description': description}
        if ingredient_ids:
            pks = []
            for gid in ingredient_ids:
                try:
                    pks.append(relay.Node.from_global_id(gid)[1])
                except Exception:
                    raise Exception('Invalid ingredient id: %s' % gid)
            data['ingredient_ids'] = pks
        serializer = RecipeSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        recipe = serializer.save()
        return CreateRecipe(recipe=recipe)

class AddIngredientToRecipe(graphene.Mutation):
    class Arguments:
        recipe_id = graphene.ID(required=True)
        ingredient_id = graphene.ID(required=True)

    recipe = graphene.Field(lambda: RecipeNode)

    @staticmethod
    def mutate(root, info, recipe_id, ingredient_id):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            rid = relay.Node.from_global_id(recipe_id)[1]
            iid = relay.Node.from_global_id(ingredient_id)[1]
            recipe = Recipe.objects.get(pk=rid)
            ingredient = Ingredient.objects.get(pk=iid)
        except Exception:
            raise Exception('Recipe or Ingredient not found')
        recipe.ingredients.add(ingredient)
        recipe.save()
        return AddIngredientToRecipe(recipe=recipe)

class RemoveIngredientFromRecipe(graphene.Mutation):
    class Arguments:
        recipe_id = graphene.ID(required=True)
        ingredient_id = graphene.ID(required=True)

    recipe = graphene.Field(lambda: RecipeNode)

    @staticmethod
    def mutate(root, info, recipe_id, ingredient_id):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            rid = relay.Node.from_global_id(recipe_id)[1]
            iid = relay.Node.from_global_id(ingredient_id)[1]
            recipe = Recipe.objects.get(pk=rid)
            ingredient = Ingredient.objects.get(pk=iid)
        except Exception:
            raise Exception('Recipe or Ingredient not found')
        recipe.ingredients.remove(ingredient)
        recipe.save()
        return RemoveIngredientFromRecipe(recipe=recipe)

class UpdateRecipe(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String()
        description = graphene.String()
        ingredient_ids = graphene.List(graphene.ID)

    recipe = graphene.Field(lambda: RecipeNode)

    @staticmethod
    def mutate(root, info, id, title=None, description=None, ingredient_ids=None):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            pk = relay.Node.from_global_id(id)[1]
            recipe = Recipe.objects.get(pk=pk)
        except Exception:
            raise Exception('Recipe not found')
        data = {}
        if title is not None:
            data['title'] = title
        if description is not None:
            data['description'] = description
        if ingredient_ids is not None:
            pks = []
            for gid in ingredient_ids:
                pks.append(relay.Node.from_global_id(gid)[1])
            data['ingredient_ids'] = pks
        serializer = RecipeSerializer(recipe, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        recipe = serializer.save()
        return UpdateRecipe(recipe=recipe)

class DeleteRecipe(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    @staticmethod
    def mutate(root, info, id):
        user = info.context.user
        if not user or not user.is_authenticated:
            raise Exception('Authentication required')
        try:
            pk = relay.Node.from_global_id(id)[1]
            recipe = Recipe.objects.get(pk=pk)
        except Exception:
            raise Exception('Recipe not found')
        recipe.delete()
        return DeleteRecipe(ok=True)

class Query(graphene.ObjectType):
    ingredient = relay.Node.Field(IngredientNode)
    all_ingredients = DjangoFilterConnectionField(IngredientNode)

    recipe = relay.Node.Field(RecipeNode)
    all_recipes = DjangoFilterConnectionField(RecipeNode)

class Mutation(graphene.ObjectType):
    create_ingredient = CreateIngredient.Field()
    update_ingredient = UpdateIngredient.Field()
    delete_ingredient = DeleteIngredient.Field()

    create_recipe = CreateRecipe.Field()
    update_recipe = UpdateRecipe.Field()
    delete_recipe = DeleteRecipe.Field()

    add_ingredient_to_recipe = AddIngredientToRecipe.Field()
    remove_ingredient_from_recipe = RemoveIngredientFromRecipe.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)
