from rest_framework import serializers
from .models import Ingredient, Recipe

class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ['id', 'name', 'description', 'created_at']

class RecipeSerializer(serializers.ModelSerializer):
    ingredients = IngredientSerializer(many=True, read_only=True)
    ingredient_ids = serializers.PrimaryKeyRelatedField(queryset=Ingredient.objects.all(), many=True, write_only=True, required=False)

    class Meta:
        model = Recipe
        fields = ['id', 'title', 'description', 'ingredients', 'ingredient_ids', 'created_at']

    def create(self, validated_data):
        ingredient_ids = validated_data.pop('ingredient_ids', [])
        recipe = Recipe.objects.create(**validated_data)
        if ingredient_ids:
            recipe.ingredients.set(ingredient_ids)
        return recipe

    def update(self, instance, validated_data):
        ingredient_ids = validated_data.pop('ingredient_ids', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if ingredient_ids is not None:
            instance.ingredients.set(ingredient_ids)
        return instance
