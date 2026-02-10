"""
Module de prétraitement linguistique
=====================================

Ce module contient les fonctions de base pour préparer les textes
avant l'analyse par les modèles IA.

Fonctions principales:
- detect_language() : Détecte la langue d'un texte
- clean_text() : Nettoie un texte (emojis, URLs, ponctuation excessive)
- normalize_text() : Normalise un texte (minuscules, espaces)
- preprocess_text() : Pipeline complet de prétraitement
"""

import re
from typing import Optional
from langdetect import detect, LangDetectException


def detect_language(text: str) -> Optional[str]:
    """
    Détecte la langue d'un texte.
    
    Args:
        text (str): Le texte à analyser
        
    Returns:
        str: Code de langue (ex: 'fr', 'en', 'es') ou None si échec
        
    Exemple:
        >>> detect_language("Bonjour le monde")
        'fr'
        >>> detect_language("Hello world")
        'en'
    """
    try:
        # Nettoyer un peu le texte avant détection
        clean = text.strip()
        if len(clean) < 3:  # Texte trop court
            return None
        
        language = detect(clean)
        return language
    
    except LangDetectException:
        # Erreur de détection (texte trop court ou invalide)
        return None


def clean_text(text: str, remove_urls: bool = True, remove_emojis: bool = True) -> str:
    """
    Nettoie un texte en enlevant les éléments indésirables.
    
    Args:
        text (str): Le texte à nettoyer
        remove_urls (bool): Retirer les URLs (défaut: True)
        remove_emojis (bool): Retirer les emojis (défaut: True)
        
    Returns:
        str: Texte nettoyé
        
    Exemple:
        >>> clean_text("Visitez https://example.com 🚀")
        'Visitez'
    """
    # Copie du texte original
    cleaned = text
    
    # 1. Retirer les URLs
    if remove_urls:
        # Pattern pour détecter les URLs (http://, https://, www.)
        url_pattern = r'https?://\S+|www\.\S+'
        cleaned = re.sub(url_pattern, '', cleaned)
    
    # 2. Retirer les emojis
    if remove_emojis:
        # Pattern pour détecter les emojis
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symboles & pictographes
            "\U0001F680-\U0001F6FF"  # transport & symboles
            "\U0001F1E0-\U0001F1FF"  # drapeaux
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+", 
            flags=re.UNICODE
        )
        cleaned = emoji_pattern.sub('', cleaned)
    
    # 3. Retirer les mentions (@username)
    cleaned = re.sub(r'@\w+', '', cleaned)
    
    # 4. Retirer les hashtags (#tag) - on garde le texte, on enlève le #
    cleaned = re.sub(r'#(\w+)', r'\1', cleaned)
    
    # 5. Retirer la ponctuation excessive (!!!, ???, etc.)
    cleaned = re.sub(r'([!?.]){2,}', r'\1', cleaned)
    
    # 6. Retirer les chiffres (optionnel, commentez si vous voulez les garder)
    # cleaned = re.sub(r'\d+', '', cleaned)
    
    return cleaned.strip()


def normalize_text(text: str, lowercase: bool = True) -> str:
    """
    Normalise un texte (minuscules, espaces multiples, etc.).
    
    Args:
        text (str): Le texte à normaliser
        lowercase (bool): Convertir en minuscules (défaut: True)
        
    Returns:
        str: Texte normalisé
        
    Exemple:
        >>> normalize_text("HELLO    WORLD")
        'hello world'
    """
    normalized = text
    
    # 1. Convertir en minuscules
    if lowercase:
        normalized = normalized.lower()
    
    # 2. Remplacer les espaces multiples par un seul espace
    normalized = re.sub(r'\s+', ' ', normalized)
    
    # 3. Retirer les espaces en début et fin
    normalized = normalized.strip()
    
    return normalized


def preprocess_text(text: str, 
                   detect_lang: bool = False,
                   clean: bool = True,
                   normalize: bool = True) -> dict:
    """
    Pipeline complet de prétraitement d'un texte.
    
    Cette fonction applique toutes les étapes de prétraitement
    et retourne un dictionnaire avec les résultats.
    
    Args:
        text (str): Le texte à prétraiter
        detect_lang (bool): Détecter la langue (défaut: False)
        clean (bool): Nettoyer le texte (défaut: True)
        normalize (bool): Normaliser le texte (défaut: True)
        
    Returns:
        dict: Dictionnaire contenant:
            - 'original': texte original
            - 'processed': texte traité
            - 'language': langue détectée (si detect_lang=True)
            - 'length': nombre de caractères du texte traité
            
    Exemple:
        >>> result = preprocess_text("Bonjour!!! 😊", detect_lang=True)
        >>> print(result)
        {
            'original': 'Bonjour!!! 😊',
            'processed': 'bonjour!',
            'language': 'fr',
            'length': 8
        }
    """
    result = {
        'original': text,
        'processed': text,
        'language': None,
        'length': 0
    }
    
    # 1. Détection de langue (sur texte original)
    if detect_lang:
        result['language'] = detect_language(text)
    
    # 2. Nettoyage
    if clean:
        result['processed'] = clean_text(result['processed'])
    
    # 3. Normalisation
    if normalize:
        result['processed'] = normalize_text(result['processed'])
    
    # 4. Calculer la longueur finale
    result['length'] = len(result['processed'])
    
    return result


# Fonction pour tester le module
def test_preprocessing():
    """
    Fonction de test pour vérifier que le module fonctionne.
    """
    print("=" * 60)
    print("TEST DU MODULE DE PRÉTRAITEMENT")
    print("=" * 60)
    
    # Test 1: Texte français avec emojis
    text1 = "Bonjour!!! Comment ça va??? 😊 J'adore le ML 🚀🚀🚀"
    print(f"\n📝 Test 1: {text1}")
    result1 = preprocess_text(text1, detect_lang=True)
    print(f"   Langue: {result1['language']}")
    print(f"   Traité: {result1['processed']}")
    
    # Test 2: Texte anglais avec URL
    text2 = "Check out this amazing site https://example.com !!! #AI #MachineLearning"
    print(f"\n📝 Test 2: {text2}")
    result2 = preprocess_text(text2, detect_lang=True)
    print(f"   Langue: {result2['language']}")
    print(f"   Traité: {result2['processed']}")
    
    # Test 3: Texte avec mention
    text3 = "Hey @john_doe, let's meet tomorrow! 😎"
    print(f"\n📝 Test 3: {text3}")
    result3 = preprocess_text(text3, detect_lang=True)
    print(f"   Langue: {result3['language']}")
    print(f"   Traité: {result3['processed']}")
    
    print("\n" + "=" * 60)
    print("✅ Tests terminés!")
    print("=" * 60)


# Point d'entrée pour tester le module directement
if __name__ == "__main__":
    test_preprocessing()