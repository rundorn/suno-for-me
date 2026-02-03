import re
from typing import List, Dict, Any

VOWEL_CLASS = {'า':'a','ะ':'a','ิ':'i','ี':'i','ุ':'u','ู':'u','ใ':'ai','ไ':'ai','เ':'e','แ':'e','โ':'o'}
CODA_GROUP = {'ก':'k','ค':'k','ข':'k','ฆ':'k','ด':'t','ต':'t','ถ':'t','ท':'t','บ':'p','ป':'p','พ':'p','ม':'m','น':'n','ณ':'n','ง':'ng','ย':'y','ร':'n','ล':'n'}

PUNCT_RE = re.compile(r"[\s\t\r\n]+")
NONTHAI_RE = re.compile(r"[^ก-๙a-zA-Z0-9]+")


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.strip()
    text = PUNCT_RE.sub(" ", text)
    return text


def split_lines(lyrics: Any) -> List[str]:
    if isinstance(lyrics, list):
        lines = [normalize_text(l) for l in lyrics]
    else:
        lines = [normalize_text(l) for l in str(lyrics).splitlines() if normalize_text(l)]
    return lines


def last_word_of_line(line: str) -> str:
    tokens = [t for t in re.split(r"\s+", line) if t]
    if not tokens:
        return ""
    last = tokens[-1]
    last = NONTHAI_RE.sub('', last)
    return last


def get_rhyme_key(word: str) -> Dict[str, str]:
    if not word:
        return {"vowel":"","coda":"","raw":word}
    vowel=''
    coda=''
    for ch in word:
        if ch in VOWEL_CLASS:
            vowel = VOWEL_CLASS[ch]
    last = word[-1]
    if last in CODA_GROUP:
        coda = CODA_GROUP[last]
    return {"vowel":vowel,"coda":coda,"raw":word}


def score_rhyme(a: Dict[str,str], b: Dict[str,str]) -> float:
    if a['vowel']==b['vowel'] and a['coda']==b['coda']:
        return 1.0
    if a['vowel']==b['vowel']:
        return 0.75
    if a['coda'] and a['coda']==b['coda']:
        return 0.6
    return 0.1


def analyze_lyrics(lyrics: Any) -> Dict[str, Any]:
    lines = split_lines(lyrics)
    line_keys=[]
    for l in lines:
        last = last_word_of_line(l)
        key = get_rhyme_key(last)
        line_keys.append({"line":l,"last_word":last,"rhyme_key":key})
    pairs=[]
    for i in range(len(line_keys)-1):
        a=line_keys[i]['rhyme_key']
        b=line_keys[i+1]['rhyme_key']
        s=score_rhyme(a,b)
        pairs.append({"a_index":i,"b_index":i+1,"score":s})
    suggestions=[]
    for p in pairs:
        if p['score']<0.6:
            suggestions.append({"line_index":p['b_index'],"candidates":[{"word":"ตัวอย่าง","score":0.5}]})
    overall = sum(p['score'] for p in pairs)/len(pairs) if pairs else 1.0
    return {"lines":line_keys,"pairs":pairs,"suggestions":suggestions,"overall_score":overall}
