# -*- coding: utf-8 -*-
"""
Módulo de Carga, Limpeza, Padronização e Enriquecimento de Dados XLSX
Desenvolvido para o Sistema de Painel BI - DefenDelas / Formulários de Atendimento,
Atendimentos da Equipe e Petições Judiciais (CEDEM).
"""

import os
import glob
import io
import re
import unicodedata
import pandas as pd
import numpy as np
from datetime import datetime

# Data de corte do painel: nenhum registro após esta data deve ser exibido
# (o painel considera atendimentos/formulários até 30/11/2026)
DATA_CUTOFF = pd.Timestamp('2026-11-30 23:59:59')

# Coordenadas e Regiões de Municípios de Santa Catarina e Principais Cidades
CITIES_DB = {
    'Florianópolis': {'lat': -27.5954, 'lon': -48.5480, 'regiao': 'Grande Florianópolis'},
    'São José': {'lat': -27.6136, 'lon': -48.6366, 'regiao': 'Grande Florianópolis'},
    'Palhoça': {'lat': -27.6455, 'lon': -48.6678, 'regiao': 'Grande Florianópolis'},
    'Biguaçu': {'lat': -27.4939, 'lon': -48.6558, 'regiao': 'Grande Florianópolis'},
    'Santo Amaro da Imperatriz': {'lat': -27.6872, 'lon': -48.7786, 'regiao': 'Grande Florianópolis'},
    'Governador Celso Ramos': {'lat': -27.3158, 'lon': -48.5589, 'regiao': 'Grande Florianópolis'},
    'Tijucas': {'lat': -27.2414, 'lon': -48.6347, 'regiao': 'Grande Florianópolis'},
    'Canelinha': {'lat': -27.2625, 'lon': -48.7667, 'regiao': 'Grande Florianópolis'},
    'São João Batista': {'lat': -27.2761, 'lon': -48.8492, 'regiao': 'Grande Florianópolis'},
    'Antônio Carlos': {'lat': -27.5186, 'lon': -48.7694, 'regiao': 'Grande Florianópolis'},
    'Águas Mornas': {'lat': -27.6975, 'lon': -48.8242, 'regiao': 'Grande Florianópolis'},
    'São Pedro de Alcântara': {'lat': -27.5672, 'lon': -48.8042, 'regiao': 'Grande Florianópolis'},
    'Anitápolis': {'lat': -27.9042, 'lon': -49.1294, 'regiao': 'Grande Florianópolis'},
    
    'Joinville': {'lat': -26.3045, 'lon': -48.8487, 'regiao': 'Norte Catarinense'},
    'Jaraguá do Sul': {'lat': -26.4850, 'lon': -49.0800, 'regiao': 'Norte Catarinense'},
    'São Francisco do Sul': {'lat': -26.2433, 'lon': -48.6381, 'regiao': 'Norte Catarinense'},
    'Itapoá': {'lat': -26.1172, 'lon': -48.6147, 'regiao': 'Norte Catarinense'},
    'Barra Velha': {'lat': -26.6322, 'lon': -48.6836, 'regiao': 'Norte Catarinense'},
    'São Bento do Sul': {'lat': -26.2503, 'lon': -49.3786, 'regiao': 'Norte Catarinense'},
    'Mafra': {'lat': -26.1114, 'lon': -49.8058, 'regiao': 'Norte Catarinense'},
    'Garuva': {'lat': -26.0294, 'lon': -48.8550, 'regiao': 'Norte Catarinense'},
    'Araquari': {'lat': -26.3708, 'lon': -48.7208, 'regiao': 'Norte Catarinense'},
    'Canoinhas': {'lat': -26.1772, 'lon': -50.3900, 'regiao': 'Norte Catarinense'},
    'Porto União': {'lat': -26.2381, 'lon': -51.0783, 'regiao': 'Norte Catarinense'},
    'Guaramirim': {'lat': -26.4731, 'lon': -49.0036, 'regiao': 'Norte Catarinense'},
    'Corupá': {'lat': -26.4253, 'lon': -49.2436, 'regiao': 'Norte Catarinense'},
    'Schroeder': {'lat': -26.4122, 'lon': -49.0733, 'regiao': 'Norte Catarinense'},
    'Campo Alegre': {'lat': -26.1931, 'lon': -49.2661, 'regiao': 'Norte Catarinense'},
    'Papanduva': {'lat': -26.3714, 'lon': -50.1411, 'regiao': 'Norte Catarinense'},
    
    'Blumenau': {'lat': -26.9194, 'lon': -49.0661, 'regiao': 'Vale do Itajaí'},
    'Itajaí': {'lat': -26.9078, 'lon': -48.6619, 'regiao': 'Vale do Itajaí'},
    'Brusque': {'lat': -27.0981, 'lon': -48.9169, 'regiao': 'Vale do Itajaí'},
    'Balneário Camboriú': {'lat': -26.9930, 'lon': -48.6353, 'regiao': 'Vale do Itajaí'},
    'Camboriú': {'lat': -27.0253, 'lon': -48.6547, 'regiao': 'Vale do Itajaí'},
    'Navegantes': {'lat': -26.8978, 'lon': -48.6547, 'regiao': 'Vale do Itajaí'},
    'Itapema': {'lat': -27.0911, 'lon': -48.6111, 'regiao': 'Vale do Itajaí'},
    'Porto Belo': {'lat': -27.1578, 'lon': -48.5539, 'regiao': 'Vale do Itajaí'},
    'Penha': {'lat': -26.7711, 'lon': -48.6475, 'regiao': 'Vale do Itajaí'},
    'Balneário Piçarras': {'lat': -26.7667, 'lon': -48.6708, 'regiao': 'Vale do Itajaí'},
    'Gaspar': {'lat': -26.9317, 'lon': -48.9592, 'regiao': 'Vale do Itajaí'},
    'Guabiruba': {'lat': -27.0850, 'lon': -48.9817, 'regiao': 'Vale do Itajaí'},
    'Indaial': {'lat': -26.8978, 'lon': -49.2319, 'regiao': 'Vale do Itajaí'},
    'Pomerode': {'lat': -26.7408, 'lon': -49.1764, 'regiao': 'Vale do Itajaí'},
    'Timbó': {'lat': -26.8233, 'lon': -49.2717, 'regiao': 'Vale do Itajaí'},
    'Rio do Sul': {'lat': -27.2142, 'lon': -49.6433, 'regiao': 'Vale do Itajaí'},
    'Ibirama': {'lat': -27.0569, 'lon': -49.5186, 'regiao': 'Vale do Itajaí'},
    'Botuverá': {'lat': -27.1989, 'lon': -49.0742, 'regiao': 'Vale do Itajaí'},
    'Agrolândia': {'lat': -27.4089, 'lon': -49.8258, 'regiao': 'Vale do Itajaí'},
    'Agronômica': {'lat': -27.2658, 'lon': -49.7119, 'regiao': 'Vale do Itajaí'},
    'Aurora': {'lat': -27.3108, 'lon': -49.6331, 'regiao': 'Vale do Itajaí'},
    'Trombudo Central': {'lat': -27.2978, 'lon': -49.7919, 'regiao': 'Vale do Itajaí'},
    'Luís Alves': {'lat': -26.7214, 'lon': -48.9328, 'regiao': 'Vale do Itajaí'},
    'Imbuia': {'lat': -27.4914, 'lon': -49.7153, 'regiao': 'Vale do Itajaí'},
    'Bombinhas': {'lat': -27.1419, 'lon': -48.5169, 'regiao': 'Vale do Itajaí'},
    'Ilhota': {'lat': -26.8994, 'lon': -48.8286, 'regiao': 'Vale do Itajaí'},
    'Doutor Pedrinho': {'lat': -26.7167, 'lon': -49.4833, 'regiao': 'Vale do Itajaí'},
    'Presidente Getúlio': {'lat': -27.0492, 'lon': -49.6228, 'regiao': 'Vale do Itajaí'},
    'Braço do Trombudo': {'lat': -27.3608, 'lon': -49.8889, 'regiao': 'Vale do Itajaí'},
    
    'Criciúma': {'lat': -28.6775, 'lon': -49.3703, 'regiao': 'Sul Catarinense'},
    'Tubarão': {'lat': -28.4736, 'lon': -49.0072, 'regiao': 'Sul Catarinense'},
    'Araranguá': {'lat': -28.9358, 'lon': -49.4858, 'regiao': 'Sul Catarinense'},
    'Imbituba': {'lat': -28.2400, 'lon': -48.6703, 'regiao': 'Sul Catarinense'},
    'Laguna': {'lat': -28.4819, 'lon': -48.7806, 'regiao': 'Sul Catarinense'},
    'Içara': {'lat': -28.7136, 'lon': -49.3000, 'regiao': 'Sul Catarinense'},
    'Urussanga': {'lat': -28.5244, 'lon': -49.3214, 'regiao': 'Sul Catarinense'},
    'Nova Veneza': {'lat': -28.6369, 'lon': -49.4989, 'regiao': 'Sul Catarinense'},
    'Sombrio': {'lat': -29.1139, 'lon': -49.6167, 'regiao': 'Sul Catarinense'},
    'Passo de Torres': {'lat': -29.3139, 'lon': -49.7239, 'regiao': 'Sul Catarinense'},
    'Braço do Norte': {'lat': -28.2736, 'lon': -49.1650, 'regiao': 'Sul Catarinense'},
    'Orleans': {'lat': -28.3589, 'lon': -49.2917, 'regiao': 'Sul Catarinense'},
    'Capivari de Baixo': {'lat': -28.4453, 'lon': -48.9567, 'regiao': 'Sul Catarinense'},
    'Jaguaruna': {'lat': -28.6144, 'lon': -49.0267, 'regiao': 'Sul Catarinense'},
    'Forquilhinha': {'lat': -28.7478, 'lon': -49.4725, 'regiao': 'Sul Catarinense'},
    'Turvo': {'lat': -28.9264, 'lon': -49.6789, 'regiao': 'Sul Catarinense'},
    'Santa Rosa do Sul': {'lat': -29.1369, 'lon': -49.7119, 'regiao': 'Sul Catarinense'},
    'Praia Grande': {'lat': -29.1961, 'lon': -50.1097, 'regiao': 'Sul Catarinense'},
    'Garopaba': {'lat': -28.0269, 'lon': -48.6144, 'regiao': 'Sul Catarinense'},
    'Gravatal': {'lat': -28.3242, 'lon': -49.0381, 'regiao': 'Sul Catarinense'},
    'Siderópolis': {'lat': -28.5981, 'lon': -49.4242, 'regiao': 'Sul Catarinense'},
    'Morro da Fumaça': {'lat': -28.6508, 'lon': -49.2131, 'regiao': 'Sul Catarinense'},
    'Balneário Arroio do Silva': {'lat': -28.9839, 'lon': -49.4189, 'regiao': 'Sul Catarinense'},
    'Balneário Rincão': {'lat': -28.8317, 'lon': -49.2350, 'regiao': 'Sul Catarinense'},
    'Cocal do Sul': {'lat': -28.6011, 'lon': -49.3264, 'regiao': 'Sul Catarinense'},
    'São João do Sul': {'lat': -29.2225, 'lon': -49.8117, 'regiao': 'Sul Catarinense'},
    
    'Lages': {'lat': -27.8158, 'lon': -50.3261, 'regiao': 'Serrana'},
    'Curitibanos': {'lat': -27.2831, 'lon': -50.5842, 'regiao': 'Serrana'},
    'São Joaquim': {'lat': -28.2936, 'lon': -49.9317, 'regiao': 'Serrana'},
    'Correia Pinto': {'lat': -27.5850, 'lon': -50.3617, 'regiao': 'Serrana'},
    'Otacílio Costa': {'lat': -27.4819, 'lon': -50.1214, 'regiao': 'Serrana'},
    'Urupema': {'lat': -27.9558, 'lon': -49.8758, 'regiao': 'Serrana'},
    'Urubici': {'lat': -28.0150, 'lon': -49.5917, 'regiao': 'Serrana'},
    'Anita Garibaldi': {'lat': -27.6936, 'lon': -51.1908, 'regiao': 'Serrana'},
    
    'Chapecó': {'lat': -27.1008, 'lon': -52.6153, 'regiao': 'Oeste Catarinense'},
    'Concórdia': {'lat': -27.2336, 'lon': -52.0231, 'regiao': 'Oeste Catarinense'},
    'Caçador': {'lat': -26.7753, 'lon': -51.0125, 'regiao': 'Oeste Catarinense'},
    'Videira': {'lat': -27.0083, 'lon': -51.1517, 'regiao': 'Oeste Catarinense'},
    'Fraiburgo': {'lat': -27.0269, 'lon': -50.9214, 'regiao': 'Oeste Catarinense'},
    'São Miguel do Oeste': {'lat': -26.7269, 'lon': -53.5186, 'regiao': 'Oeste Catarinense'},
    'Xanxerê': {'lat': -26.8747, 'lon': -52.4039, 'regiao': 'Oeste Catarinense'},
    'Joaçaba': {'lat': -27.1772, 'lon': -51.5033, 'regiao': 'Oeste Catarinense'},
    'Maravilha': {'lat': -26.7617, 'lon': -53.1728, 'regiao': 'Oeste Catarinense'},
    'Pinhalzinho': {'lat': -26.8458, 'lon': -52.9933, 'regiao': 'Oeste Catarinense'},
    'Monte Carlo': {'lat': -27.2236, 'lon': -50.9819, 'regiao': 'Oeste Catarinense'},
    'Campos Novos': {'lat': -27.4019, 'lon': -51.2253, 'regiao': 'Oeste Catarinense'},
    'Seara': {'lat': -27.1519, 'lon': -52.3117, 'regiao': 'Oeste Catarinense'},
    'São Lourenço do Oeste': {'lat': -26.3592, 'lon': -52.8517, 'regiao': 'Oeste Catarinense'},
    'Guarujá do Sul': {'lat': -26.3853, 'lon': -53.5328, 'regiao': 'Oeste Catarinense'},
    'Romelândia': {'lat': -26.5058, 'lon': -53.3153, 'regiao': 'Oeste Catarinense'},
    'Itapiranga': {'lat': -27.1689, 'lon': -53.7631, 'regiao': 'Oeste Catarinense'},
    'Mondaí': {'lat': -27.1064, 'lon': -53.4008, 'regiao': 'Oeste Catarinense'},
    'Quilombo': {'lat': -26.7289, 'lon': -52.7231, 'regiao': 'Oeste Catarinense'},
    'Paraíso': {'lat': -26.6158, 'lon': -53.6706, 'regiao': 'Oeste Catarinense'},
    'Jupiá': {'lat': -26.3986, 'lon': -52.7236, 'regiao': 'Oeste Catarinense'},
    
    'Curitiba': {'lat': -25.4284, 'lon': -49.2733, 'regiao': 'Outro Estado (PR)'},
    'Campo Largo': {'lat': -25.4597, 'lon': -49.5275, 'regiao': 'Outro Estado (PR)'},
    'São Paulo': {'lat': -23.5505, 'lon': -46.6333, 'regiao': 'Outro Estado (SP)'},
    'Porto Alegre': {'lat': -30.0346, 'lon': -51.2177, 'regiao': 'Outro Estado (RS)'},
}

def remove_accents(text):
    if not isinstance(text, str):
        return ''
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)]).lower().strip()

def normalize_city(raw_name):
    if not isinstance(raw_name, str) or not raw_name.strip():
        return 'Não informado'
    
    s = raw_name.strip()
    s = re.sub(r'[\r\n\t]+', ' ', s)
    s = re.sub(r'\s*[/,-]?\s*SC\b.*', '', s, flags=re.IGNORECASE)
    s = re.sub(r'\s*[/,-]?\s*Santa Catarina\b.*', '', s, flags=re.IGNORECASE)
    s = re.sub(r'\s*[/,-]?\s*Brasil\b.*', '', s, flags=re.IGNORECASE)
    s = s.strip()
    
    slug = remove_accents(s)
    slug = re.sub(r'[^a-z0-9\s]', '', slug).strip()
    
    if slug in ['nao informado', 'nao especificado']:
        return 'Não informado'
    
    synonyms = {
        'florianopolis': 'Florianópolis',
        'florianoplis': 'Florianópolis',
        'floripa': 'Florianópolis',
        'fln': 'Florianópolis',
        'tapera': 'Florianópolis',
        'tapera da base': 'Florianópolis',
        'sao jose': 'São José',
        's jose': 'São José',
        'palhoca': 'Palhoça',
        'biguacu': 'Biguaçu',
        'criciuma': 'Criciúma',
        'joinville': 'Joinville',
        'brusque': 'Brusque',
        'busque': 'Brusque',
        'itapoa': 'Itapoá',
        'barra velha': 'Barra Velha',
        'sao francisco do sul': 'São Francisco do Sul',
        'sao chico': 'São Francisco do Sul',
        'sao francisco': 'São Francisco do Sul',
        'balneario arroio do silva': 'Balneário Arroio do Silva',
        'arroio do silva': 'Balneário Arroio do Silva',
        'balneario picarras': 'Balneário Piçarras',
        'picarras': 'Balneário Piçarras',
        'balneario balance': 'Balneário Camboriú',
        'balneario camboriu': 'Balneário Camboriú',
        'bc': 'Balneário Camboriú',
        'cam oriu': 'Camboriú',
        'camboriu': 'Camboriú',
        'navegantes': 'Navegantes',
        'ararangua': 'Araranguá',
        'imbituba': 'Imbituba',
        'itajai': 'Itajaí',
        'fraiburgo': 'Fraiburgo',
        'friburgo': 'Fraiburgo',
        'passo de torres': 'Passo de Torres',
        'guabiruba sul': 'Guabiruba',
        'guabiruba': 'Guabiruba',
        'jaragua do sul': 'Jaraguá do Sul',
        'jaragua': 'Jaraguá do Sul',
        'lages': 'Lages',
        'chapeco': 'Chapecó',
        'nova veneza': 'Nova Veneza',
        'itapema': 'Itapema',
        'monte carlos': 'Monte Carlo',
        'monte carlo': 'Monte Carlo',
        'blumenau': 'Blumenau',
        'tubarao': 'Tubarão',
        'cacador': 'Caçador',
        'concordia': 'Concórdia',
        'gaspar': 'Gaspar',
        'laguna': 'Laguna',
        'sombrio': 'Sombrio',
        'tijucas': 'Tijucas',
        'videira': 'Videira',
        'porto belo': 'Porto Belo',
        'santo amaro da imperatriz': 'Santo Amaro da Imperatriz',
        'santo amaro': 'Santo Amaro da Imperatriz',
        'sao pedro de alcantara': 'São Pedro de Alcântara',
        'anitapolis': 'Anitápolis',
        'luis alves': 'Luís Alves',
        'sao bento do sul': 'São Bento do Sul',
        'governador celso ramos': 'Governador Celso Ramos',
        'icara': 'Içara',
        'urussanga': 'Urussanga',
        'canelinha': 'Canelinha',
        'mafra': 'Mafra',
        'curitibanos': 'Curitibanos',
        'sao joaquim': 'São Joaquim',
        'penha': 'Penha',
        'rio do sul': 'Rio do Sul',
        'forquilhinha': 'Forquilhinha',
        'turvo': 'Turvo',
        'praia grande': 'Praia Grande',
        'garopaba': 'Garopaba',
        'sao miguel do oeste': 'São Miguel do Oeste',
        'xanxere': 'Xanxerê',
        'joacaba': 'Joaçaba',
        'maravilha': 'Maravilha',
        'pinhalzinho': 'Pinhalzinho',
        'braco do norte': 'Braço do Norte',
        'orleans': 'Orleans',
        'gravatal': 'Gravatal',
        'termas do gravatal': 'Gravatal',
        'sideropolis': 'Siderópolis',
        'morro da fumaca': 'Morro da Fumaça',
        'guaramirim': 'Guaramirim',
        'corupa': 'Corupá',
        'schroeder': 'Schroeder',
        'campo alegre': 'Campo Alegre',
        'papanduva': 'Papanduva',
        'botuvera': 'Botuverá',
        'agrolandia': 'Agrolândia',
        'agronomica': 'Agronômica',
        'aurora': 'Aurora',
        'trombudo central': 'Trombudo Central',
        'guaruja do sul': 'Guarujá do Sul',
        'romelandia': 'Romelândia',
        'itapiranga': 'Itapiranga',
        'mondai': 'Mondaí',
        'quilombo': 'Quilombo',
        'imbuia': 'Imbuia',
        'paraiso': 'Paraíso',
        'curitiba': 'Curitiba',
        'campo largo': 'Campo Largo',
        'porto alegre': 'Porto Alegre',
        'sao paulo': 'São Paulo',
        'anita garibaldi': 'Anita Garibaldi',
        'balneario rincao': 'Balneário Rincão',
        'rincao': 'Balneário Rincão',
        'jupia': 'Jupiá',
        'bombinhas': 'Bombinhas',
        'ilhota': 'Ilhota',
        'doutor pedrinho': 'Doutor Pedrinho',
        'presidente getulio': 'Presidente Getúlio',
        'braco do trombudo': 'Braço do Trombudo',
        'cocal do sul': 'Cocal do Sul',
        'sao joao do sul': 'São João do Sul',
    }
    
    for key, std_name in sorted(synonyms.items(), key=lambda x: len(x[0]), reverse=True):
        if slug == key or slug.startswith(key + ' ') or slug.endswith(' ' + key):
            return std_name
            
    for std_name in CITIES_DB.keys():
        if remove_accents(std_name) == slug:
            return std_name
            
    return s.title()

def get_city_coords_and_region(city_name):
    if city_name in CITIES_DB:
        info = CITIES_DB[city_name]
        return info['lat'], info['lon'], info['regiao']
    return None, None, 'Outras Regiões / Não Identificado'

def normalize_age_bracket(val):
    if pd.isna(val) or not str(val).strip() or str(val).strip().lower() in ['nan', 'none', '']:
        return 'Não informado'
    s = str(val).strip()
    
    if 'menor' in s.lower() or '<' in s or '17' in s:
        return 'Menor de 18 anos'
    if '18' in s and '25' in s:
        return '18 a 25 anos'
    if '26' in s and '35' in s:
        return '26 a 35 anos'
    if '36' in s and '40' in s:
        return '36 a 40 anos'
    if '41' in s and '45' in s:
        return '41 a 45 anos'
    if '46' in s and '55' in s:
        return '46 a 55 anos'
    if '56' in s and '65' in s:
        return '56 a 65 anos'
    if '66' in s and '75' in s:
        return '66 a 75 anos'
    if '76' in s and '85' in s:
        return '76 a 85 anos'
    if '85' in s or '86' in s or 'mais' in s.lower():
        return 'Mais de 85 anos'
        
    return s

def normalize_race(val):
    if pd.isna(val) or not str(val).strip():
        return 'Não informado'
    s = str(val).strip().capitalize()
    slug = remove_accents(s)
    if 'branc' in slug:
        return 'Branca'
    if 'pard' in slug or 'maren' in slug or 'moren' in slug:
        return 'Parda'
    if 'pret' in slug or 'negr' in slug:
        return 'Preta'
    if 'indig' in slug:
        return 'Indígena'
    if 'amar' in slug or 'orient' in slug:
        return 'Amarela'
    if 'prefiro' in slug or 'nao' in slug:
        return 'Prefiro não informar'
    return s

def normalize_gender(val):
    if pd.isna(val) or not str(val).strip():
        return 'Prefiro não informar / Não informado'
    s = str(val).strip()
    slug = remove_accents(s)
    if 'cis' in slug:
        return 'Mulher cisgênero'
    if 'trans' in slug or 'travesti' in slug:
        return 'Mulher trans / Transgênero / Travesti'
    if 'binari' in slug or 'nb' in slug:
        return 'Pessoa Não-binária'
    if any(k in slug for k in ['prefiro', 'nao informado', 'nao entendi', '?']):
        return 'Prefiro não informar / Não informado'
    if any(k in slug for k in ['mulher', 'fem', 'mujer', 'hetero', 'crianca']):
        return 'Mulher (declaração simples e variações)'
    return 'Mulher (declaração simples e variações)'

def normalize_marital_status(val):
    if pd.isna(val) or not str(val).strip():
        return 'Não informado'
    s = str(val).strip()
    slug = remove_accents(s)
    if 'solteir' in slug:
        return 'Solteira'
    if 'casad' in slug:
        return 'Casada'
    if 'estavel' in slug or 'uniao' in slug or 'amasiad' in slug or 'junto' in slug or 'conviv' in slug:
        return 'União Estável'
    if 'divorc' in slug:
        return 'Divorciada'
    if 'separad' in slug or 'desquitad' in slug:
        return 'Separada'
    if 'viuv' in slug:
        return 'Viúva'
    return 'Outro / Não informado'

def normalize_area(val):
    if pd.isna(val) or not str(val).strip():
        return 'Não informado'
    s = str(val).strip().capitalize()
    slug = remove_accents(s)
    if 'rural' in slug:
        return 'Zona rural'
    if 'urban' in slug:
        return 'Zona urbana'
    return 'Não informado'

def extract_agressor_items(val):
    if pd.isna(val) or not str(val).strip():
        return ['Não informado / Sem especificação']
    s = remove_accents(str(val)).lower().strip()
    if any(k in s for k in ['site da defensoria', 'nan', 'none', 'nao informado', 'nao se aplica', 'colegas', 'pela delegacia']):
        return ['Não informado / Sem especificação']

    items = []

    # Caso especial: novo(a) companheiro(a) de ex-companheiro(a)
    if 'ex-companheiro de sua ex-companheira' in s or 'ex-companheira de ex-companheiro' in s:
        items.append('Ex-companheiro(a) / Ex-marido')
    else:
        ex_partner_pat = r'(ex[-\s]*(?:companheir[oa]?|companhiro|companheio|marid[oa]?|namorad[oa]?|espos[oa]?|conjuge))'
        if re.search(ex_partner_pat, s):
            items.append('Ex-companheiro(a) / Ex-marido')

        # Companheiro(a) atual (removendo antes menções a ex-parceiro para evitar falso positivo)
        s_sem_ex = re.sub(ex_partner_pat, ' ', s)
        if re.search(r'\b(companheir[oa]?|companhiro|marido|namorad[oa]?|espos[oa]?|conjuge)\b', s_sem_ex):
            items.append('Companheiro / Cônjuge (atual)')

    # Vínculos familiares e outros vínculos individualizados
    if re.search(r'\b(genitor|pai)\b', s):
        items.append('Pai (Genitor)')
    if re.search(r'\b(genitora|mae)\b', s):
        items.append('Mãe (Genitora)')
    if re.search(r'\bfilh[oa]s?\b', s):
        items.append('Filho(a)')
    if re.search(r'\birma[o]?s?\b', s):
        items.append('Irmão/Irmã')
    if re.search(r'\bti[oa]s?\b', s):
        items.append('Tio(a)')
    if re.search(r'\b(ex[-\s]*)?sogr[oa]s?\b', s):
        items.append('Sogro / Ex-sogro')
    if re.search(r'\bcunhad[oa]s?\b', s):
        items.append('Cunhado(a)')
    if re.search(r'\bprim[oa]s?\b', s):
        items.append('Primo(a)')
    if re.search(r'\bgenro\b', s):
        items.append('Genro')
    if re.search(r'\bnora\b', s):
        items.append('Nora')
    if re.search(r'\bsobrinh[oa]s?\b', s):
        items.append('Sobrinho(a)')
    if re.search(r'\bpadrasto\b', s):
        items.append('Padrasto')
    if re.search(r'\bnet[oa]s?\b', s):
        items.append('Neto(a)')
    if re.search(r'\bex[-\s]*amig[oa]s?\b', s):
        items.append('Ex-amigo(a)')
    if any(k in s for k in ['familiar', 'parent']):
        items.append('Outros familiares (sem especificação)')

    if not items:
        items.append('Outros vínculos informados')

    seen = set()
    uniq = [it for it in items if not (it in seen or seen.add(it))]
    return uniq

def normalize_agressor_profile(val):
    items = extract_agressor_items(val)
    return ', '.join(items) if items else 'Não informado / Sem especificação'

def extract_violence_types(text):
    """
    Classifica com rigor os 5 tipos canônicos de violência da Lei Maria da Penha (Art. 7º):
    1. Violência Psicológica
    2. Violência Física
    3. Violência Patrimonial
    4. Violência Moral
    5. Violência Sexual
    """
    if pd.isna(text) or not isinstance(text, str):
        return {
            'viol_psicologica': False,
            'viol_fisica': False,
            'viol_patrimonial': False,
            'viol_moral': False,
            'viol_sexual': False,
            'medida_protetiva': False,
            'demanda_familia_guarda_pensao': False,
            'tipos_violencia_5': []
        }
        
    s = remove_accents(text).lower()
    
    is_psico = bool(re.search(r'(psicolog|verbal|ofens|ofend|humilh|xing|gritos|gritar|deboch|persegui|control|terror|tortura psic|abuso psic|destruicao emoc|ameac|matar|morte|arma|faca|tiro|revolver|vai me matar|medo de morrer|perigo|stalking|vigi|ligacoes sem parar|mensagens sem parar|chantag|manipul|diminu|inferno|me proibe|isol|me perturba|nao me deixa em paz)', s))
    is_fisica = bool(re.search(r'(fisic|agred|agress|bateu|bater|machuc|soco|tapa|empurr|puxao|puxou|cabelo|esgan|enforc|hematoma|marcas|espanc|lesao|estape|paulada|chute|chutou|coronhada|facada|mord|arranh|queimad|violencia corporal|bofetada|atropel)', s))
    is_patrimonial = bool(re.search(r'(patrimonial|bens|dinheiro|financeir|cartao|conta|quebrou|destruiu|estragou|roubou|tomou|furto|reteve|bloqueou|veiculo|carro|moto|celular quebrou|sem renda|corte|sustento|documento|tomou meus|destruicao de bens|queimar|vendeu minhas coisas|prejuizo financeiro)', s))
    is_moral = bool(re.search(r'(moral|caluni|difam|injuri|expos|mentira|acusacao falsa|reputacao|fotos intimas|vazou|difamando|falsa acusacao|denegri|honra|difamatoria|caluniosa|falsas acusacoes)', s))
    is_sexual = bool(re.search(r'(sexual|abuso sexual|estupr|forcada|relacao forcada|tocar|passar a mao|assedio|violencia sexual|forcou a ter|forcar a ter|ato libidinoso|importunacao sexual)', s))
    
    is_protetiva = bool(re.search(r'(medida protetiva|protetiva|maria da penha|descumpr|afastamento|intima|boletim|b\.o|delegacia|oficial de justica)', s))
    is_familia = bool(re.search(r'(pensao|alimento|guarda|filh|filha|crianca|menor|divorcio|partilha|visita|paternidade|convivencia)', s))
    
    tipos_5 = []
    if is_psico: tipos_5.append('Violência Psicológica')
    if is_fisica: tipos_5.append('Violência Física')
    if is_patrimonial: tipos_5.append('Violência Patrimonial')
    if is_moral: tipos_5.append('Violência Moral')
    if is_sexual: tipos_5.append('Violência Sexual')
    
    return {
        'viol_psicologica': is_psico,
        'viol_fisica': is_fisica,
        'viol_patrimonial': is_patrimonial,
        'viol_moral': is_moral,
        'viol_sexual': is_sexual,
        'medida_protetiva': is_protetiva,
        'demanda_familia_guarda_pensao': is_familia,
        'tipos_violencia_5': tipos_5
    }

def extract_referral_channel(text):
    if pd.isna(text) or not isinstance(text, str) or not text.strip():
        return 'Não informado'
    s = remove_accents(text).lower().strip()
    
    if any(k in s for k in ['delegacia', 'policia', 'catarina', 'dpcami', 'boletim']):
        return 'Delegacia / Polícia Civil / Polícia Militar / Rede Catarina'
    if any(k in s for k in ['cras', 'creas', 'assistencia social', 'assistente social', 'posto de saude', 'posto', 'hospital', 'saude']):
        return 'CRAS / CREAS / Assistência Social / Saúde'
    if any(k in s for k in ['forum', 'tribunal', 'judiciario', 'ministerio publico', 'promotoria', 'vara', 'juizado', 'oficial de justica', 'despacho']):
        return 'Fórum / Poder Judiciário / Ministério Público / MPU'
    if any(k in s for k in ['defensoria', 'defensora', 'triagem', 'balcao', 'ouvidoria defensoria', 'dpe']):
        return 'Defensoria Pública (Atendimento/Triagem/Balcão)'
    if any(k in s for k in ['google', 'internet', 'site', 'pesquisa', 'online', 'chatgpt', 'chat gpt', 'chat.gpt', 'ia', 'inteligencia artificial', 'instagram', 'redes sociais', 'rede social', 'aplicativo', 'dola']):
        return 'Internet / Google / Pesquisa Online'
    if any(k in s for k in ['amig', 'familiar', 'conhecid', 'mae', 'filha', 'colega', 'vizinh', 'parente']):
        return 'Indicação de Amigos / Familiares / Conhecidos'
        
    return 'Outros encaminhamentos'

def mask_name(val):
    if not isinstance(val, str) or not val.strip():
        return '***'
    parts = val.strip().split()
    if len(parts) == 1:
        return parts[0][0].upper() + '***'
    return ' '.join([p[0].upper() + '.' for p in parts if p])

def mask_cpf(val):
    if pd.isna(val) or not str(val).strip():
        return '***'
    digits = re.sub(r'\D', '', str(val))
    if len(digits) >= 11:
        return f'***.{digits[3:6]}.{digits[6:9]}-**'
    return '***.***.***-**'

def mask_rg(val):
    if pd.isna(val) or not str(val).strip():
        return '***'
    return '***.***-**'

def mask_phone(val):
    if pd.isna(val) or not str(val).strip():
        return '***'
    digits = re.sub(r'\D', '', str(val))
    if len(digits) >= 10:
        return f'({digits[:2]}) 9****-{digits[-4:]}'
    return '(**) 9****-****'

def mask_email(val):
    if not isinstance(val, str) or '@' not in val:
        return '***'
    user, domain = val.split('@', 1)
    if len(user) <= 2:
        masked_user = user[0] + '***'
    else:
        masked_user = user[:2] + '***' + user[-1]
    return f'{masked_user}@{domain}'

def match_column(col_name):
    c = remove_accents(str(col_name)).lower().strip()
    
    if re.search(r'\b(carimbo|timestamp|data/hora|data_hora)\b', c) or c.startswith('data de atendimento'):
        return 'data_hora'
    if re.search(r'\bnome\b', c) or c == 'coluna 2':
        return 'nome'
    if re.search(r'\b(celular|whatsapp)\b', c) or c == 'coluna 3':
        return 'celular'
    if re.search(r'\b(fixo|telefone fixo)\b', c):
        return 'telefone_fixo'
    if re.search(r'\b(e-mail|email)\b', c) or c == 'coluna 4':
        return 'email'
    if re.search(r'\b(nascimento|data de nascimento)\b', c) or c == 'coluna 5':
        return 'data_nascimento'
    if re.search(r'\bcpf\b', c) or c == 'coluna 6':
        return 'cpf'
    if re.search(r'\brg\b', c) or c == 'coluna 7':
        return 'rg'
    if re.search(r'\b(faixa etaria|faixa_etaria)\b', c) or (re.search(r'\bidade\b', c) and 'identidade' not in c and 'cidade' not in c):
        return 'faixa_etaria'
    if re.search(r'\b(estado civil|estado_civil)\b', c):
        return 'estado_civil'
    if re.search(r'\b(racial|raca|etnia)\b', c) or re.search(r'\bcor\b', c):
        return 'raca_cor'
    if re.search(r'\b(genero|identidade de genero)\b', c):
        return 'identidade_genero'
    if re.search(r'\b(endereco|logradouro)\b', c):
        return 'endereco'
    if re.search(r'\b(municipio|cidade)\b', c):
        return 'municipio'
    if re.search(r'\b(tipo de area|zona)\b', c):
        return 'tipo_area'
    if re.search(r'\b(fatos|violencia sofrida|relato|conte resumidamente|tipo da violencia)\b', c):
        return 'relato_fatos'
    if re.search(r'\b(agressor|agressora|perfil|relacao com a pessoa|pessoa que praticou)\b', c):
        return 'perfil_agressor'
    if re.search(r'\b(conheceu|como conheceu|forma conheceu)\b', c):
        return 'como_conheceu'
        
    return None

def process_single_dataframe(df, source_file, sheet_name):
    col_mapping = {}
    used_canonicals = set()
    
    for col in df.columns:
        canonical = match_column(col)
        if canonical and canonical not in used_canonicals:
            col_mapping[col] = canonical
            used_canonicals.add(canonical)
            
    df_renamed = df.rename(columns=col_mapping)
    
    expected_cols = [
        'data_hora', 'nome', 'celular', 'telefone_fixo', 'email', 
        'data_nascimento', 'cpf', 'rg', 'faixa_etaria', 'estado_civil', 
        'raca_cor', 'identidade_genero', 'endereco', 'municipio', 
        'tipo_area', 'relato_fatos', 'perfil_agressor', 'como_conheceu'
    ]
    
    for ec in expected_cols:
        if ec not in df_renamed.columns:
            df_renamed[ec] = np.nan
            
    res = df_renamed[expected_cols].copy()
    res['fonte_arquivo'] = source_file
    res['fonte_aba'] = str(sheet_name)
    
    res = res.dropna(subset=['nome', 'relato_fatos', 'data_hora'], how='all')
    return res

def load_data_from_excel(file_source, filename='Planilha'):
    dfs = []
    try:
        if hasattr(file_source, 'seek'):
            file_source.seek(0)
        xl = pd.ExcelFile(file_source)
        for sheet in xl.sheet_names:
            if 'atend' in remove_accents(sheet) or 'peti' in remove_accents(sheet):
                continue
            try:
                df = xl.parse(sheet)
                if df is not None and not df.empty:
                    df_proc = process_single_dataframe(df, filename, sheet)
                    if not df_proc.empty:
                        dfs.append(df_proc)
            except Exception as e:
                print(f'Erro ao processar aba {sheet} de {filename}: {e}')
    except Exception as e:
        print(f'Erro ao abrir Excel {filename}: {e}')
        
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()

def find_data_files(folder_path='.'):
    search_dirs = [folder_path]
    dados_subfolder = os.path.join(folder_path, 'dados')
    if os.path.exists(dados_subfolder) and os.path.isdir(dados_subfolder):
        search_dirs.append(dados_subfolder)
        
    found = []
    for sdir in search_dirs:
        patterns = [os.path.join(sdir, '*.xlsx'), os.path.join(sdir, '*.xls')]
        for pat in patterns:
            for file_path in glob.glob(pat):
                fname = os.path.basename(file_path)
                if fname.startswith('~$') or 'backup' in fname.lower() or 'consolidado' in fname.lower():
                    continue
                found.append(file_path)
                
    # Se 'controle_dados.xlsx' existir, ele é a base primária oficial consolidada.
    # Evita carregar arquivos duplicados do mesmo controle.
    has_controle_dados = any(os.path.basename(f).lower() == 'controle_dados.xlsx' for f in found)
    if has_controle_dados:
        found = [f for f in found if os.path.basename(f).lower() == 'controle_dados.xlsx' or not ('controle' in os.path.basename(f).lower())]
        
    return found

def load_all_data(folder_path='.', uploaded_files=None):
    all_dfs = []
    file_paths = find_data_files(folder_path)
    for file_path in file_paths:
        fname = os.path.basename(file_path)
        df_file = load_data_from_excel(file_path, fname)
        if not df_file.empty:
            all_dfs.append(df_file)
                    
    if uploaded_files:
        for uf in uploaded_files:
            fname = uf.name
            if fname.startswith('~$') or 'backup' in fname.lower():
                continue
            df_up = load_data_from_excel(uf, fname)
            if not df_up.empty:
                all_dfs.append(df_up)
                
    if not all_dfs:
        return pd.DataFrame()
        
    combined = pd.concat(all_dfs, ignore_index=True)
    if 'data_hora' in combined.columns and combined['data_hora'].dropna().count() > 0:
        combined = combined.drop_duplicates(subset=['data_hora', 'municipio', 'faixa_etaria', 'relato_fatos'], keep='first')
    else:
        combined = combined.drop_duplicates(keep='first')

    combined = enrich_dataframe(combined)

    # Considerar apenas registros até DATA_CUTOFF (30/11/2026)
    if 'municipio' in combined.columns:
        combined = combined[combined['municipio'].astype(str).str.lower() != 'manaus'].copy()

    if 'data_hora' in combined.columns:
        combined = combined[
            combined['data_hora'].isna() | (combined['data_hora'] <= DATA_CUTOFF)
        ].copy()

    return combined

def enrich_dataframe(df):
    if df.empty:
        return df
        
    df = df.copy()
    
    # 1. Tratar Datas e Dias da Semana Reais de Envio do Formulário pelas Mulheres
    df['data_hora'] = pd.to_datetime(df['data_hora'], errors='coerce')
    df['data'] = df['data_hora'].dt.date
    df['ano'] = df['data_hora'].dt.year
    df['mes'] = df['data_hora'].dt.month
    df['mes_ano'] = df['data_hora'].dt.strftime('%Y-%m')
    df['hora'] = df['data_hora'].dt.hour
    
    dias_map = {
        0: 'Segunda-feira',
        1: 'Terça-feira',
        2: 'Quarta-feira',
        3: 'Quinta-feira',
        4: 'Sexta-feira',
        5: 'Sábado',
        6: 'Domingo'
    }
    df['dia_semana'] = df['data_hora'].dt.dayofweek.map(dias_map)
    
    df['municipio'] = df['municipio'].apply(normalize_city)
    df['faixa_etaria'] = df['faixa_etaria'].apply(normalize_age_bracket)
    df['raca_cor'] = df['raca_cor'].apply(normalize_race)
    df['identidade_genero'] = df['identidade_genero'].apply(normalize_gender)
    df['estado_civil'] = df['estado_civil'].apply(normalize_marital_status)
    df['tipo_area'] = df['tipo_area'].apply(normalize_area)
    df['perfil_agressor_rotulo'] = df['perfil_agressor'].apply(normalize_agressor_profile)
    df['perfil_agressor_lista'] = df['perfil_agressor'].apply(extract_agressor_items)
    df['canal_origem'] = df['como_conheceu'].apply(extract_referral_channel)
    
    coords_regions = [get_city_coords_and_region(m) for m in df['municipio']]
    df['lat'] = [cr[0] for cr in coords_regions]
    df['lon'] = [cr[1] for cr in coords_regions]
    df['regiao_sc'] = [cr[2] for cr in coords_regions]
    
    # 5 Tipos Canônicos de Violência da Lei Maria da Penha
    viol_extractions = [extract_violence_types(f) for f in df['relato_fatos']]
    df['viol_psicologica'] = [v['viol_psicologica'] for v in viol_extractions]
    df['viol_fisica'] = [v['viol_fisica'] for v in viol_extractions]
    df['viol_patrimonial'] = [v['viol_patrimonial'] for v in viol_extractions]
    df['viol_moral'] = [v['viol_moral'] for v in viol_extractions]
    df['viol_sexual'] = [v['viol_sexual'] for v in viol_extractions]
    
    # Contextos adicionais
    df['medida_protetiva'] = [v['medida_protetiva'] for v in viol_extractions]
    df['demanda_familia_guarda_pensao'] = [v['demanda_familia_guarda_pensao'] for v in viol_extractions]
    
    # Lista e contagem estrita dos 5 tipos de violência
    df['tipos_violencia_lista'] = [v['tipos_violencia_5'] for v in viol_extractions]
    df['qtd_violencias'] = [len(v['tipos_violencia_5']) for v in viol_extractions]
    df['violencias_rotulo'] = df['tipos_violencia_lista'].apply(lambda x: ', '.join(x) if x else 'Não especificada')
    
    df['nome_mascarado'] = df['nome'].apply(mask_name)
    df['cpf_mascarado'] = df['cpf'].apply(mask_cpf)
    df['rg_mascarado'] = df['rg'].apply(mask_rg)
    df['celular_mascarado'] = df['celular'].apply(mask_phone)
    df['email_mascarado'] = df['email'].apply(mask_email)
    
    return df

def categorize_atendimento_modalidade(val):
    if not val or pd.isna(val):
        return 'Outros'
    s = str(val).lower()
    if any(k in s for k in ['telefone', 'telefonfe', 'telrdone', 'telerfone', 'telefonte', 'telefona', 'telfone', 'dtelefone', 'whatsapp']):
        return 'Telefone (mensagem)'
    if 'vídeo' in s or 'video' in s:
        return 'Atendimento por vídeo'
    if 'e-mail' in s or 'email' in s or 'e-amil' in s:
        return 'E-mail'
    if 'presencial' in s:
        return 'Atendimento presencial'
    if 'encaminhamento' in s:
        return 'Encaminhamento formal'
    if 'petição' in s or 'peticao' in s or 'mpu' in s:
        return 'Petição / demanda jurídica'
    if 'contato' in s or 'conversa' in s or 'reunião' in s or 'reuniao' in s:
        return 'Articulação de rede / órgãos'
    return 'Atendimento geral'

def load_atendimentos_from_excel(file_source, filename='Planilha'):
    try:
        if hasattr(file_source, 'seek'):
            file_source.seek(0)
        xl = pd.ExcelFile(file_source)
        sheet_atend = None
        for s in xl.sheet_names:
            if 'atend' in remove_accents(s):
                sheet_atend = s
                break
                
        if not sheet_atend:
            return pd.DataFrame()
            
        df_raw = xl.parse(sheet_atend, header=None)
        if df_raw.empty or df_raw.shape[1] < 2:
            return pd.DataFrame()
            
        df = pd.DataFrame()
        df['data_raw'] = df_raw.iloc[:, 0]
        df['modalidade_raw'] = df_raw.iloc[:, 1]
        df['responsavel'] = df_raw.iloc[:, 2] if df_raw.shape[1] > 2 else 'Equipe'
        
        df = df.dropna(subset=['data_raw', 'modalidade_raw', 'responsavel'], how='all').copy()
        df = df[df['responsavel'].astype(str).str.strip().str.lower() != 'pendente'].copy()
        
        df['data'] = pd.to_datetime(df['data_raw'], errors='coerce')
        df['data'] = df['data'].ffill()
        df['data_apenas'] = df['data'].dt.date
        df['ano'] = df['data'].dt.year
        df['mes'] = df['data'].dt.month
        df['mes_ano'] = df['data'].dt.strftime('%Y-%m')
        meses_rotulo_map = {
            '2026-01': 'Jan/2026', '2026-02': 'Fev/2026', '2026-03': 'Mar/2026',
            '2026-04': 'Abr/2026', '2026-05': 'Mai/2026', '2026-06': 'Jun/2026',
            '2026-07': 'Jul/2026', '2026-08': 'Ago/2026', '2026-09': 'Set/2026',
            '2026-10': 'Out/2026', '2026-11': 'Nov/2026', '2026-12': 'Dez/2026'
        }
        df['mes_rotulo'] = df['mes_ano'].map(meses_rotulo_map).fillna(df['mes_ano'])
        
        dias_map = {0: 'Segunda-feira', 1: 'Terça-feira', 2: 'Quarta-feira', 3: 'Quinta-feira', 4: 'Sexta-feira', 5: 'Sábado', 6: 'Domingo'}
        df['dia_semana'] = df['data'].dt.dayofweek.map(dias_map)
        
        df['modalidade'] = df['modalidade_raw'].astype(str).str.strip()
        df['categoria_modalidade'] = df['modalidade'].apply(categorize_atendimento_modalidade)
        df['responsavel'] = df['responsavel'].astype(str).str.strip().replace({'nan': 'Não informado', 'None': 'Não informado'})
        
        df['fonte_arquivo'] = filename
        df['fonte_aba'] = sheet_atend
        return df
    except Exception as e:
        print(f"Erro ao carregar atendimentos de {filename}: {e}")
        return pd.DataFrame()

def load_atendimentos_data(folder_path='.', uploaded_files=None):
    all_dfs = []
    file_paths = find_data_files(folder_path)
    for file_path in file_paths:
        fname = os.path.basename(file_path)
        df_at = load_atendimentos_from_excel(file_path, fname)
        if not df_at.empty:
            all_dfs.append(df_at)
                    
    if uploaded_files:
        for uf in uploaded_files:
            fname = uf.name
            if fname.startswith('~$') or 'backup' in fname.lower():
                continue
            df_at = load_atendimentos_from_excel(uf, fname)
            if not df_at.empty:
                all_dfs.append(df_at)
                
    if not all_dfs:
        return pd.DataFrame()
        
    combined = pd.concat(all_dfs, ignore_index=True)

    # Considerar atendimentos até DATA_CUTOFF (30/11/2026)
    if 'data' in combined.columns:
        combined = combined[
            combined['data'].isna() | (combined['data'] <= DATA_CUTOFF)
        ].copy()

    return combined

def categorize_peticao_tipo(val):
    if not val or pd.isna(val):
        return 'Petições diversas / manifestações intermediárias'
    s = remove_accents(str(val)).lower().strip()
    
    # 1. Pedido de MPU e habilitação -> MPU
    if 'mpu e habilitacao' in s:
        return 'Pedidos de medidas protetivas de urgência - MPU'
    # 2. Descumprimento de MPU (inclui pedidos de prisão)
    if 'descumprimento' in s or 'prisao' in s:
        return 'Petições de descumprimento de MPU'
    # 3. Recursos (Agravos, apelações, embargos, contrarrazões, RESE)
    if any(k in s for k in ['agravo', 'apelac', 'embargo', 'contrarrazoes', 'rese', 'recurso']):
        return 'Recursos (Agravos, apelações, etc.)'
    # 4. Pedidos de MPU (iniciais e incidentais)
    if 'mpu' in s and 'revoga' not in s:
        return 'Pedidos de medidas protetivas de urgência - MPU'
    # 5. Pedidos de habilitação nos autos (exclusivamente habilitação pura)
    if 'habilita' in s and 'diversas' not in s and 'mpu' not in s:
        return 'Pedidos de habilitação nos autos'
    # 6. Revogação / Flexibilização de MPU
    if 'revoga' in s or 'flexibilizacao' in s:
        return 'Pedidos de revogação/flexibilização de MPU'
    # 7. Petições diversas / manifestações intermediárias
    return 'Petições diversas / manifestações intermediárias'

def load_peticoes_from_excel(file_source, filename='Planilha'):
    try:
        if hasattr(file_source, 'seek'):
            file_source.seek(0)
        xl = pd.ExcelFile(file_source)
        sheet_pet = None
        for s in xl.sheet_names:
            if 'peti' in remove_accents(s):
                sheet_pet = s
                break
                
        if not sheet_pet:
            return pd.DataFrame()
            
        df_raw = xl.parse(sheet_pet, skiprows=2)
        if df_raw.empty or df_raw.shape[1] < 2:
            return pd.DataFrame()
            
        df_raw = df_raw.dropna(subset=[df_raw.columns[0], df_raw.columns[1]], how='all')
        
        df = pd.DataFrame()
        df['mes_nome'] = df_raw.iloc[:, 0].astype(str).str.strip().str.capitalize()
        df['tipo_peticao'] = df_raw.iloc[:, 1].astype(str).str.strip()
        df['data_protocolo'] = pd.to_datetime(df_raw.iloc[:, 3], errors='coerce') if df_raw.shape[1] > 3 else pd.NaT
        
        df = df[~df['mes_nome'].astype(str).str.lower().isin(['nan', 'none', '<na>', '', 'mês', 'mes'])].copy()
        df = df[~df['tipo_peticao'].astype(str).str.lower().isin(['nan', 'none', '<na>', '', 'petição', 'peticao'])].copy()
        
        df['categoria_peticao'] = df['tipo_peticao'].apply(categorize_peticao_tipo)
        
        meses_ordem = {
            'janeiro': 1, 'fevereiro': 2, 'março': 3, 'marco': 3,
            'abril': 4, 'maio': 5, 'junho': 6, 'julho': 7,
            'agosto': 8, 'setembro': 9, 'outubro': 10, 'novembro': 11, 'dezembro': 12
        }
        df['mes_num'] = df['mes_nome'].apply(lambda m: meses_ordem.get(remove_accents(str(m)).lower(), 0))
        if DATA_CUTOFF is not None:
            df = df[df['mes_num'] <= DATA_CUTOFF.month].copy()
        df['mes_ano'] = df.apply(
            lambda r: f"2026-{r['mes_num']:02d}" if r['mes_num'] > 0 else "2026-N/D", axis=1
        )
        
        df['fonte_arquivo'] = filename
        df['fonte_aba'] = sheet_pet
        return df
    except Exception as e:
        print(f"Erro ao carregar petições de {filename}: {e}")
        return pd.DataFrame()

def load_peticoes_data(folder_path='.', uploaded_files=None):
    all_dfs = []
    file_paths = find_data_files(folder_path)
    for file_path in file_paths:
        fname = os.path.basename(file_path)
        df_pt = load_peticoes_from_excel(file_path, fname)
        if not df_pt.empty:
            all_dfs.append(df_pt)
                    
    if uploaded_files:
        for uf in uploaded_files:
            fname = uf.name
            if fname.startswith('~$') or 'backup' in fname.lower():
                continue
            df_pt = load_peticoes_from_excel(uf, fname)
            if not df_pt.empty:
                all_dfs.append(df_pt)
                
    if not all_dfs:
        return pd.DataFrame()
        
    combined = pd.concat(all_dfs, ignore_index=True)
    return combined


def load_consolidated_mulheres_data(folder_path='.', uploaded_files=None):
    """
    Carrega a base oficial consolidada e deduplicada de mulheres atendidas
    do arquivo Dados_Consolidados_Anonimizados_CEDEM_2026_Novembro.xlsx (aba Base_BI).
    Garante conformidade com a LGPD e indicadores oficiais de mulheres únicas.
    """
    import glob
    target_filename = 'Dados_Consolidados_Anonimizados_CEDEM_2026_Novembro.xlsx'
    candidates = []
    
    if uploaded_files:
        for uf in uploaded_files:
            if 'consolidado' in uf.name.lower() or target_filename.lower() in uf.name.lower():
                candidates.append(uf)
                
    search_dirs = [
        folder_path,
        os.path.join(folder_path, 'dados'),
        os.path.join(os.path.expanduser('~'), 'Downloads'),
        r'C:\Users\barbarasimoes\Downloads'
    ]
    for sdir in search_dirs:
        if os.path.exists(sdir):
            p = os.path.join(sdir, target_filename)
            if os.path.exists(p) and p not in candidates:
                candidates.append(p)
            for match in glob.glob(os.path.join(sdir, '*consolidado*.xlsx')):
                if match not in candidates and not os.path.basename(match).startswith('~$'):
                    candidates.append(match)
                    
    for candidate in candidates:
        try:
            if hasattr(candidate, 'seek'):
                candidate.seek(0)
            xl = pd.ExcelFile(candidate)
            sheet_bi = None
            for s in xl.sheet_names:
                if 'base_bi' in remove_accents(s).lower() or 'base' in remove_accents(s).lower():
                    sheet_bi = s
                    break
            if sheet_bi:
                df = xl.parse(sheet_bi)
                df.columns = [str(c).strip() for c in df.columns]
                if 'Categoria_Atendimento' in df.columns and 'Mulheres_Atendidas' in df.columns:
                    df = df.dropna(subset=['Categoria_Atendimento', 'Mulheres_Atendidas']).copy()
                    df['Mulheres_Atendidas'] = pd.to_numeric(df['Mulheres_Atendidas'], errors='coerce').fillna(0).astype(int)
                    df['Categoria_Exibicao'] = df['Categoria_Atendimento'].apply(
                        lambda x: 'Atendidas com judicialização' if 'com judicializa' in str(x).lower()
                        else ('Atendidas sem judicialização (apenas orientação)' if 'sem judicializa' in str(x).lower() or 'orienta' in str(x).lower()
                        else str(x))
                    )
                    return df
        except Exception as e:
            print(f"Erro ao ler arquivo consolidado {candidate}: {e}")
            
    return pd.DataFrame({
        'Categoria_Atendimento': [
            'Atendidas por vídeo com judicialização',
            'Atendidas por vídeo sem judicialização (apenas orientação)'
        ],
        'Categoria_Exibicao': [
            'Atendidas com judicialização',
            'Atendidas sem judicialização (apenas orientação)'
        ],
        'Mulheres_Atendidas': [199, 109]
    })

def load_all_dashboard_data(folder_path='.', uploaded_files=None):
    df_forms = load_all_data(folder_path=folder_path, uploaded_files=uploaded_files)
    df_atend = load_atendimentos_data(folder_path=folder_path, uploaded_files=uploaded_files)
    df_pet = load_peticoes_data(folder_path=folder_path, uploaded_files=uploaded_files)
    df_consol = load_consolidated_mulheres_data(folder_path=folder_path, uploaded_files=uploaded_files)
    return {
        'formularios': df_forms,
        'atendimentos': df_atend,
        'peticoes': df_pet,
        'mulheres_consolidadas': df_consol
    }
