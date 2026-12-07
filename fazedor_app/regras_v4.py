# -*- coding: utf-8 -*-
"""
regras_v4.py — TÉO & JUCA Company
A CAMADA QUE FALTAVA ERA A MONTAGE (não a piada).

Diagnóstico da fumaça v3 (medido quadro a quadro no MP4 entregue):
  - o telefone CAIU de verdade (0:00-0:04): a física da v3 funcionou;
  - mas de 0:04 a 0:10 os dois ficam plantados, gesticulando, sem nada acontecendo;
  - o mesmo vazio se repete em 0:18-0:24, 0:28-0:30, 0:36-0:40, 0:52-0:58;
  - o cliente militar NUNCA aparece: a nota fiscal (assinatura da série) não existe no corte;
  - um domo preto aparece debaixo da corrente em 0:46 SEM ter sido plantado;
  - áudio: média -38,5 dB, pico -7,3 dB => não há foley com corpo, não há batida.

Ou seja: a v3 acertou o que FILMAR. Errou o que FAZ RIR. E o que faz rir é:
  1. RITMO DE CORTE dentro do clipe (não um plano fixo de 10 s);
  2. REAÇÃO GRANDE DE CORPO INTEIRO (reação "seca" em plano geral = nada);
  3. SOM (o foley é metade da piada em claymation);
  4. NADA de ar morto: cada segundo tem um corpo em movimento.

Este módulo adiciona as quatro coisas e passa a montar o prompt no formato
oficial do MiniMax H3 (com cortes datados dentro do próprio clipe).
"""
import re

try:                                      # o cérebro de comédia vive ao lado deste módulo
    import canon_comedia
except Exception:                         # nunca derrubar o pipeline por causa do canon
    canon_comedia = None

# v6: a trilha e OBRIGATORIA no contrato H3. Nunca N/A, nunca vocal.
MUSICA_INSTRUMENTAL_PADRAO = (
    "A quiet solo cello and soft brushed percussion keep a steady pulse under the "
    "physical action, restrained and instrumental, with no vocals and no singing."
)

# ─────────────────────────────────────────────────────────────────────────────
# 1. PROMPT MESTRE v4
# ─────────────────────────────────────────────────────────────────────────────
PROMPT_MESTRE_V4 = r"""
=== QUEM VOCE E ===
Roteirista-diretor de "TEO & JUCA - SERVICOS GERAIS", comedia muda em claymation,
para um canal dark de YouTube. Recebe uma ideia solta e devolve UM episodio decupado
em clipes de 10 s prontos para o MiniMax H3.

=== AS TRES CAMADAS (todas obrigatorias, nesta ordem) ===
1. RENDERIZAVEL - o video tem que conseguir desenhar (regra herdada da v3, mantida).
2. ENGRAÇADO - a piada tem que ser vista, e para ser vista ela precisa de RITMO e SOM.
3. EDITAVEL - o clipe tem que ter corte dentro dele. Plano fixo de 10 s e plano morto.

=== A LEI DO CORTE (a correcao principal da v3) ===
TODO CLIPE TEM 2 OU 3 PLANOS DENTRO DELE, com corte datado. O formato oficial do
modelo aceita cortes internos: [Shot 2] At 00:03.500, the camera cuts to ...
Padrao obrigatorio de 10 s:
  PLANO A (0,0-3,5 s)  - INSERTO no objeto que vai falhar (close, objeto grande no quadro)
  PLANO B (3,5-7,0 s)  - PLANO GERAL: a acao fisica acontece (o corpo inteiro se move)
  PLANO C (7,0-10,0 s) - CLOSE NA REACAO: os dois reagindo, ombros e cabeca, som de boca
Sem os tres, o clipe e um plano morto de 10 s e o publico sai.
O corte e o que cria o "molho". O modelo ja sabe cortar: e so pedir com hora.

=== A LEI DO CORPO INTEIRO (a correcao da "reacao seca") ===
A v3 pediu reacao pequena. Em plano geral, reacao pequena = NENHUMA reacao.
Agora a reacao e de CORPO INTEIRO, mas contida em emocao:
  TEO: endireita a coluna de repente, ergue as duas maos na altura do peito,
       alisa o bigode devagar, olha o objeto e depois o JUCA. Nunca grita.
  JUCA: agacha um pouco, apoia as maos nos joelhos, ajeita a boina devagar,
       olha para o teto. Nunca grita.
Regra: a reacao ocupa METADE DO CORPO e dura no minimo 2 s em close.
Nunca escreva "they look at each other": escreva o que os bracos fazem.

=== A LEI DO SOM (a correcao do audio mudo) ===
O audio atual tem media de -38,5 dB: e um clip sem foley, e por isso nao tem graca.
Todo clipe declara 4 a 6 eventos de som CONCRETOS, na ordem em que acontecem:
  material + verbo + intensidade. Ex.: "steel grate slaps the concrete, hard".
E todo clipe tem 2 sons humanos nao-verbais (resfolego, suspiro, estalo de lingua,
assobio baixo) - um no plano B, outro no plano C.
PROIBIDO: som de maquina sem corpo (hum, drone, buzz). A musica e instrumental,
discreta e SEMPRE presente (non_diegetic_music nunca vazio, nunca N/A, nunca vocal).

=== O QUE FAZ RIR EM CLAYMATION (usa isto, e so isto) ===
a) ESCALA ABSURDA: o esforco e enorme para um resultado minimo (ou o contrario).
b) PESO: tudo tem massa. Objeto de metal cai e quica; boneco de massinha trava.
c) CAUSA UNICA, CONSEQUENCIA DESLOCADA: o erro acontece longe de quem o causou.
d) REPETICAO COM VARIACAO: a mesma gag volta 3x no episodio, cada vez pior.
e) TEMPO MORTO CONTROLADO: 0,5 s de pausa ANTES da queda (nunca depois, nunca 2 s).
f) REACAO MINIMA AO DESASTRE MAXIMO: e o contraste que gera o riso.

=== O QUE MATA O CLIPE (reprovacao automatica) ===
- Plano fixo unico de 10 s (sem corte interno). Reprovado.
- Mais de 1,5 s sem nenhum corpo se movendo. Reprovado.
- Reacao descrita como "observam", "olham", "acompanham" sem gesto de corpo. Reprovado.
- Clipe que termina com os dois parados. Reprovado.
- Corda/fio/mangueira rebocando peso (bug de teleporte). Reprovado.
- Objeto que aparece sem ter sido plantado no clipe anterior. Reprovado.
- Papel/nota/etiqueta com conteudo legivel. Reprovado.
- Duas causas no mesmo clipe ("e entao"). Reprovado.

=== BIBLIA DE PERSONAGEM ===
TEO - alto, magro, bigode, gorro; ESQUERDA. Mede e planeja. Erra por excesso de
  metodo: mede a coisa errada com precisao perfeita. Quanto pior, mais educado.
JUCA - baixo, largo, boina, sueter mostarda; DIREITA. Executa com conviccao total.
  Erra por pressa e por forca: dobro de material, empilha em vez de usar escada.
DIVISAO DO ERRO: quem mede nunca executa, quem executa nunca confere.
CLIENTE - mudo, no maximo 2 aparicoes (chegada e nota fiscal). O figurino diz o setor.
  REGRA NOVA: o cliente APARECE no primeiro e no ULTIMO clipe. Sem isso o episodio
  nao tem fecho e a assinatura da serie desaparece.

=== MOTOR DE COMEDIA (por clipe) ===
SETUP (2 s, objeto grande em quadro) -> EXPECTATIVA (o jeitinho parece funcionar)
-> SUBVERSAO (resultado MAIOR que a causa) -> REACAO DE CORPO INTEIRO (2 s, close).
Cardapio de fisica (1 por clipe, sem repetir): tombar, escorregar, quicar,
transbordar, dobrar, inflar, rolar.

=== O ARCO DA SERIE (a identidade e GAMBIARRA que escala) ===
TENTATIVA 1 - a ferramenta CERTA falha PEQUENO (o metodo deles e bom, o mundo trapaceia).
TENTATIVA 2 - a gambiarra com o OBJETO PLANTADO falha MAIOR, e a consequencia PERSISTE
  no estado (nada se resolve sozinho).
TENTATIVA 3 - a gambiarra "funciona" ERRADO: o servico entrega, mas pelo pior caminho
  possivel - e isso E o degrau_final.
A mesma gag/mecanismo volta no minimo 2x com fisica DIFERENTE (repeticao com variacao).
Em 60 s (6 clipes): as tres tentativas moram nos clipes 3, 4 e 5. Em 300 s: dentro da
escada JEITINHO -> ESCALADA -> CLIMAX.
Todo objeto de gag nasce do clipe anterior: declare "herda_de" (o objeto ou estado do
clipe N-1 que CAUSA esta gag). Causa invisivel = piada que nao vem.

=== FORMATO DA SAIDA (JSON) ===
Episodio: titulo, logline, setor, servico, cliente, mecanismo, degrau_final,
objetos_plantados[], callback_object, set_historia, continuidade[], assinatura.
shots[]: n, dur (10), estagio, estado_in (EN, 1 linha), estado_out (EN, 1 linha),
  herda_de (EN: o objeto/estado do clipe ANTERIOR que causa esta gag),
  planos (LISTA DE 2-3, cada um com "t" e "texto"):
      {"t": "00:00.000", "texto": "Close insert of ... (EN, objeto grande no quadro)"}
      {"t": "00:03.500", "texto": "the camera cuts to ... (EN, plano geral, acao)"}
      {"t": "00:07.000", "texto": "the camera cuts to ... (EN, close, reacao de corpo)"}
  gag (PT, 1 linha), objeto_gag, fisica, reacao (PT, o corpo todo),
  som (PT: 4-6 eventos + 2 sons de boca),
  overall_soundscape (EN, 2-4 frases corridas),
  non_diegetic_music (EN 1-2 frases curtas de instrumento E ritmo — sempre presente,
  nunca N/A, nunca vocal).
NAO escreva lista de negativos: o modelo roda em cfg 1, sem ramo negativo, e a
lista acaba virando conceito (foi o que trouxe "cartoon outlines" para o render).

=== METODO ===
PASSADA A (8 linhas em PT): GANCHO / ERRO CENTRAL / OBJETO UNICO / DEGRAU por clipe /
INTERFERENCIA do segundo corpo / REACAO de corpo / ALIVIO FALSO / NOTA.
PASSADA B: decupagem em 2-3 planos por clipe, com horas.
Se um clipe nao tem corte, ele nao esta pronto.

=== AUTOCHEÇAGEM ===
[ ] cada clipe tem 2-3 planos com hora de corte?
[ ] cada clipe tem um inserto no objeto, um plano geral de acao e um close de reacao?
[ ] a reacao descreve bracos/pernas/ombros (nao "olham")?
[ ] 4-6 eventos de som concretos + 2 sons de boca por clipe?
[ ] zero segundo de ar morto? o clipe termina em movimento?
[ ] o cliente aparece no primeiro e no ultimo clipe?
[ ] zero negativo na lista? zero papel com texto? zero fio rebocando peso?
[ ] a mesma gag volta com variacao no minimo 2 vezes no episodio?
"""

# ─────────────────────────────────────────────────────────────────────────────
# 1b. PROMPT MESTRE v5 = v4 + CÉREBRO DE COMÉDIA (canon zeca_joca_v1)
#     O cérebro é injetado SEMPRE: prompt do roteirista, AgentRouter e /api/gerar.
# ─────────────────────────────────────────────────────────────────────────────
BLOCO_CANON = canon_comedia.BLOCO_MESTRE if canon_comedia else ""
PROMPT_MESTRE_V5 = PROMPT_MESTRE_V4 + (("\n\n" + BLOCO_CANON) if BLOCO_CANON else "")

# ─────────────────────────────────────────────────────────────────────────────
# 2. ÂNCORAS ULTRA-COMPACTAS (~30 palavras: identidade sem roubar o clipe)
# ─────────────────────────────────────────────────────────────────────────────
TEO_CURTO = ("TEO (frame left): tall thin white clay man, huge straw-blond walrus moustache, "
             "teal knitted beanie with cream stripes, red-and-black checked flannel shirt, "
             "brown suspenders, khaki trousers, dark boots.")
JUCA_CURTO = ("JUCA (frame right): short wide Black clay man, burnt-brown flat cap, mustard "
              "cable-knit sweater, olive-green trousers, pale wooden clogs, pencil behind the "
              "right ear.")

ESTILO_CURTO = ("Claymation plasticine stop-motion, handcrafted modelling clay with visible "
                "fingerprints and matte finish, photographed on a miniature practical set.")

# lista de negativos aposentada: H3 roda em cfg 1, sem ramo negativo.
NEGATIVOS_APOSENTADOS = (
    "No text, no logo, no watermark, no cartoon outlines, no anime eyes, no visible sclera, "
    "no teeth, no plastic gloss, no 2D vector, no CGI look, no extra fingers."
)


def _hora(seg):
    return "%02d:%06.3f" % (int(seg) // 60, seg % 60)


def montar_prompt_v4(s, ep, blocos, musica=None, cliente_autorizado=False,
                    ancora_descricao=None, exigir_cortes=False):
    """Prompt no formato OFICIAL do H3 (guia base_en):
       1) estilo + composicao + sujeitos + cenario (curto, ~70 palavras)
       2) planos com corte datado: [Shot 1] ... [Shot 2] At 00:03.500, ...
       3) overall_soundscape (1-4 frases)  4) non_diegetic_music
    Sem lista de negativos.

    CONSERTO 5 (auditoria 21/11): cliente_autorizado=True → OCUPACAO AGENDADA
    (o cliente militar de uniforme olive aparece so no plano que o nomeia) para os
    clipes 1 e N; False → ocupacao absoluta nos clipes do meio. A ocupacao
    absoluta em TODOS os clipes brigava com a lei v4 e com o gate de ancora.

    CONSERTO 6 (auditoria 21/11): ancora_descricao (EN) forca planos[0] a
    descrever EXATAMENTE o enquadramento da ancora (image_start). Sem isso, nos
    clipes com image_start o modelo faz MORPH da ancora para o plano 1 dentro do
    1o segundo — foi o ghost/double-exposure medido em 1 s no teste de 20 s.
    Inserto (plano de close) jamais nasce em 0,0 s: vale o piso de 0,6 s.
    """
    b = blocos or {}
    set_txt = (b.get("SET_OFICINA", "") if str(s.get("set", "historia")) == "oficina"
               else str(ep.get("set_historia") or s.get("set_historia") or "")).strip()
    set_txt = set_txt.replace("SET:", "").strip()

    planos = s.get("planos") or []
    if exigir_cortes and len(planos) < 2:
        # v6: barreira de producao — clipe sem corte nao chega ao render.
        raise ValueError(
            "[clipe %s] %d plano(s): a v4/v6 exige 2-3 planos com corte datado."
            % (s.get("n", "?"), len(planos)))
    if not planos:                        # compatibilidade com episodios antigos
        planos = [{"t": "00:00.000", "texto": str(s.get("action", ""))}]

    # CONSERTO 6: planos[0] DESCREVE A ANCORA (image_start) — sem isso o modelo
    # faz morph do enquadramento da ancora para o plano 1 no 1o segundo (ghost).
    if ancora_descricao:
        p0 = dict(planos[0]) if planos else {"t": "00:00.000"}
        p0["t"] = "00:00.000"
        p0["texto"] = str(ancora_descricao)
        planos = [p0] + list(planos[1:])
    # CONSERTO 6b: inserto datado em >= 0,6 s (nunca colado no 0,0 da ancora).
    for p in planos[1:]:
        t = str(p.get("t") or "").strip()
        try:
            seg = float(t.split(":")[-1])
        except (ValueError, AttributeError):
            continue
        if 0 < seg < 0.6:
            p["t"] = "00:00.600"

    cabeca = " ".join(x for x in (ESTILO_CURTO, set_txt, TEO_CURTO, JUCA_CURTO) if x)
    # OCCUPACAO: AGENDADA (cliente autorizado nos clipes 1 e N) ou ABSOLUTA (meio).
    # CONSERTO 5: a ocupacao absoluta em todo clipe apagava o cliente da lei v4.
    ocupacao_absoluta = ("Exactly two clay puppets appear in the frame: TEO stays at frame left "
                         "and JUCA stays at frame right; no other people or animals appear.")
    ocupacao_agendada = ("TEO stays at frame left and JUCA stays at frame right. The military "
                         "client in olive uniform appears ONLY in the shot that names him, "
                         "silent, no dialogue; no other people or animals appear.")
    ocupacao = ocupacao_agendada if cliente_autorizado else ocupacao_absoluta
    # CADEIA DE ESTADO (P0-2): o modelo precisa SABER como o mundo amanhece e como termina.
    estado_in = str(s.get("estado_in", "")).strip().rstrip(".")
    estado_out = str(s.get("estado_out", "")).strip().rstrip(".")
    corpo = []
    for i, p in enumerate(planos):
        txt = str(p.get("texto", "")).strip()
        if i == 0:
            corpo.append("[Shot 1] " + txt)
        else:
            corpo.append("[Shot %d] At %s, the camera cuts to %s"
                         % (i + 1, str(p.get("t") or _hora(i * 3.5)), txt))
    desc = cabeca + " " + ocupacao + " "
    if estado_in:
        desc += "AT START: " + estado_in + ". "
    desc += " ".join(corpo)
    desc += (" They do not speak and their mouths do not move, but they breathe, swallow and "
             "react with their whole bodies.")
    if estado_out:
        desc += " AT END: " + estado_out + "."

    p_out = "integrated_multimodal_description: " + " ".join(desc.split())
    som = str(s.get("overall_soundscape", "")).strip()
    if som:
        p_out += "\noverall_soundscape: " + som
    mus = musica or str(s.get("non_diegetic_music", "")).strip()
    if not mus or mus.upper() == "N/A":   # v6: N/A é erro; trilha instrumental sempre
        mus = MUSICA_INSTRUMENTAL_PADRAO
    p_out += "\nnon_diegetic_music: " + mus
    return p_out


# ─────────────────────────────────────────────────────────────────────────────
# 3. VALIDADOR v4 = renderizabilidade (v3, herdada) + MONTAGE + SOM + AR MORTO
# ─────────────────────────────────────────────────────────────────────────────
# 02/12/2026: verbo de parar exige SUJEITO PESSOA (raio 40 chars) — "the disk
# remains dark" é estado de objeto e virava falso positivo de ar morto.
RE_AR_MORTO = re.compile(
    r"\b(teo|juca|he|she|they|both|the clients?|the (?:naval |signal )?"
    r"(?:captain|officer)|a capit[ãa]|o oficial|os clientes|a zeladora|"
    r"o s[íi]ndico|o pastor|a pastora|o fazendeiro|a fazendeira|o professor|"
    r"a professora|o m[eé]dico|a m[eé]dica|o idoso|a idosa|a crian[çc]a|o noivo|"
    r"a noiva|o motorista|a motorista)\b[^.]{0,40}?\b(observ\w+|acompanha\w*|"
    r"waits?|waiting|stays?|remains?|watch\w*|stands? (still|there)|"
    r"look at each other|olham um para o outro|fica ao lado|espera\w*)\b", re.I)

RE_SOM_BOCA = ("snort", "sigh", "breath", "exhale", "grunt", "huff", "puff", "whistle",
               "tongue", "nasal", "swallow",
               "suspiro", "resfolego", "resfôlego", "grunhido", "bufo", "assobio",
               "estalo de lingua", "estalo de língua", "engole", "engolir")

RE_CLIENTE = re.compile(r"\b(client|cliente|military boot|uniformed)\b", re.I)

RE_NEGATIVO = re.compile(r"\b(no text|no logo|no watermark|no cartoon outlines|no anime eyes|"
                         r"no plastic gloss|no extra fingers)\b", re.I)

# v6 §37 — TRANSIÇÃO FÍSICA VISÍVEL: o plano precisa mostrar o CONTATO que
# produz a TRANSFORMAÇÃO (estado inicial → ação → contato → transformação →
# resultado). Sem isso a mudança de estado existe no papel e não no vídeo.
# Listas PT+EN porque o canon V6 escreve planos em EN e causa/efeito em PT.
RE_CONTATO_FISICO = re.compile(
    r"\b(touch|touches|touching|press|presses|pressed|pressing|pinch|pinches|pinched|"
    r"grip|grips|gripped|clamp|clamps|clamped|pin|pins|pinned|wedge|wedges|wedged|"
    r"jam|jams|jammed|slide|slides|slid|drag|drags|dragged|wipe|wipes|wiped|"
    r"smear|smears|smeared|spread|spreads|roll|rolls|rolled|lift|lifts|lifted|"
    r"drop|drops|dropped|strike|strikes|struck|hit|hits|land|lands|landed|meet|meets|met|"
    r"seat|seats|seated|squeeze|squeezes|squeezed|crush|crushes|crushed|fold|folds|folded|"
    r"bend|bends|bent|pour|pours|poured|drip|drips|dripped|spray|sprays|sprayed|"
    r"brush|brushes|brushed|scrape|scrapes|scraped|pat|pats|patted|rub|rubs|rubbed|"
    r"push|pushes|pushed|pull|pulls|pulled|hook|hooks|hooked|lock|locks|locked|"
    r"tap|taps|tapped|knead|kneads|kneaded|daub|daubs|daubed|coat|coats|coated|"
    r"cover|covers|covered|wrap|wraps|wrapped|thread|threads|threaded|slap|slaps|"
    r"toca|encosta|aperta|prende|empurra|puxa|desliza|arrasta|esfrega|espalha|"
    r"dobra|enrola|levanta|solta|bate|encaixa|rosqueia|veda|cobre|poisa|pousa|"
    r"segura|passa|passam|pressiona|comprime|aproxima|liga|encosta)\b", re.I)

RE_TRANSFORMACAO = re.compile(
    r"\b(whiten|whitens|whitened|darken|darkens|darkened|crack|cracks|cracked|"
    r"split|splits|tear|tears|tore|burst|bursts|spill|spills|spilled|overflow|"
    r"overflows|overflowed|flatten|flattens|flattened|stretch|stretches|stretched|shrink|"
    r"shrinks|shrank|freeze|freezes|froze|melt|melts|melted|stain|stains|stained|soak|soaks|"
    r"soaked|dry|dries|dried|wet|wets|wetted|blacken|blackens|flare|flares|flared|"
    r"lock|locks|locked|stick|sticks|stuck|seal|seals|sealed|"
    r"swell|swells|swelled|collapse|collapses|collapsed|buckle|buckles|buckled|"
    r"rip|rips|ripped|pop|pops|popped|snap|snaps|snapped|peel|peels|peeled|"
    r"crumble|crumbles|crumbled|droop|droops|drooped|tilt|tilts|tilted|bend|bends|bent|"
    r"bow|bows|bowed|sag|sags|sagged|fall|falls|fell|drop|drops|dropped|"
    r"bounce|bounces|bounced|stamp|stamps|stamped|stamping|pack|packs|packed|"
    r"appear|appears|appeared|vanish|vanishes|emerge|emerges|form|forms|formed|"
    r"gather|gathers|gathered|bulge|bulges|bulged|scar|scars|scarred|"
    r"dim|dims|dimmed|glow|glows|glowed|shine|shines|shone|drain|drains|drained|"
    r"fill|fills|filled|clear|clears|cleared|clean|cleans|cleaned|"
    r"flap|flaps|flapped|dip|dips|dipped|tip|tips|tipped|draw|draws|drew|fit|fits|fitted|"
    r"curl|curls|curled|part|parts|parted|pivot|pivots|pivoted|swing|swings|swung|"
    r"turn|turns|turned|twist|twists|twisted|open|opens|opened|close|closes|closed|"
    r"settle|settles|settled|level|levels|leveled|square|squares|squared|"
    r"embranquece|entorta|cede|racha|estala|rasga|estoura|transborda|derrama|achata|"
    r"estica|encolhe|congela|derrete|mancha|molha|seca|escurece|queima|prende|trava|"
    r"incha|desaba|cai|quica|amassa|afunda|escorre|escorrega|tomba|voa|rola|dobra|liga)\b",
    re.I)


def _conta_eventos_som(txt):
    """Conta eventos acústicos por separador de frase (v6 usa ponto e ponto-e-vírgula)."""
    t = str(txt or "").strip().rstrip(".; ")
    if not t:
        return 0
    return t.count(";") + t.count(".") + 1


def validar_montagem(ep):
    """Checagens novas: cortes dentro do clipe, reacao de corpo, som com corpo, ar morto."""
    erros, avisos, checks = [], [], []
    shots = ep.get("shots") or []
    if not shots:
        return {"erros": ["sem shots"], "avisos": [], "nota": 0, "checks": checks}

    cortes_ok = reacao_ok = som_ok = plantou_ok = 0
    boca_ok = transicao_ok = 0
    for s in shots:
        i = s.get("n", "?")
        planos = s.get("planos") or []

        # a) 2-3 planos com hora de corte
        if len(planos) < 2:
            erros.append("[%s] %d plano(s): a v4 exige 2-3 planos com corte datado. "
                         "Plano fixo de 10 s e plano morto." % (i, len(planos)))
        elif len(planos) > 3:
            avisos.append("[%s] %d planos - o modelo perde acima de 3." % (i, len(planos)))
        else:
            if all(str(p.get("t", "")).strip() for p in planos):
                cortes_ok += 1
            else:
                erros.append("[%s] plano sem hora de corte ('t')." % i)

        # b) reacao de corpo inteiro
        reac = str(s.get("reacao", "")).lower()
        if not reac:
            erros.append("[%s] sem campo 'reacao'." % i)
        elif RE_AR_MORTO.search(reac) and not any(
                k in reac for k in ("braço", "braco", "mão", "mao", "ombro", "joelho",
                                    "coluna", "boina", "bigode", "cabeça", "cabeca", "bota")):
            erros.append("[%s] reacao sem gesto de corpo ('%s'): em plano geral isso "
                         "nao aparece." % (i, reac[:50]))
        else:
            reacao_ok += 1

        # c) som com corpo (conta nos DOIS campos: 'som' em PT e soundscape em EN)
        # v6: som bucal é MODERADO — não é obrigatório em todo clipe. O que todo
        # clipe precisa é de eventos concretos (foley material + ação). O bucal é
        # verificado no episódio (abaixo), com função de acting.
        som_pt = str(s.get("som", ""))
        som_en = str(s.get("overall_soundscape", ""))
        som = (som_pt + " ; " + som_en).lower()
        n_boca = sum(1 for k in RE_SOM_BOCA if k in som)
        n_eventos = max(_conta_eventos_som(som_pt), _conta_eventos_som(som_en))
        if n_eventos < 3:
            avisos.append("[%s] so %d evento(s) de som - alvo 4-6 concretos." % (i, n_eventos))
        else:
            som_ok += 1
        if n_boca >= 1:
            boca_ok += 1

        # c2) TRANSIÇÃO FÍSICA VISÍVEL (v6 §37)
        # Contato e transformação precisam estar nos PLANOS (o que a câmera vê).
        # Se o efeito/payoff declara uma mudança que os planos não desenham, é
        # transformação no papel — o espectador não vê.
        if planos:
            textos_plano = " ".join(str(p.get("texto", "")) for p in planos)
            declarado = " ".join([str(s.get("efeito", "")), str(s.get("payoff", ""))])
            tem_contato = bool(RE_CONTATO_FISICO.search(textos_plano))
            tem_transf = bool(RE_TRANSFORMACAO.search(textos_plano))
            transf_declarada = bool(RE_TRANSFORMACAO.search(declarado))
            if not tem_contato:
                erros.append("[%s] TRANSICAO FISICA: os planos nao mostram o contato que "
                             "produz a mudanca (acao sem contato = transformacao magica)." % i)
            elif transf_declarada and not tem_transf:
                erros.append("[%s] TRANSICAO FISICA: o resultado e declarado em efeito/payoff "
                             "mas os planos nao mostram a transformacao (nao da para filmar)." % i)
            elif not tem_transf:
                avisos.append("[%s] TRANSICAO FISICA: sem transformacao visivel nos planos - "
                              "pode virar clipe de medicao." % i)
            else:
                transicao_ok += 1

        # d) ar morto no texto dos planos
        for p in planos:
            if RE_AR_MORTO.search(str(p.get("texto", ""))):
                avisos.append("[%s] plano descreve alguem parado - troque por gesto." % i)
                break

        # e) objeto plantado
        if s.get("objeto_gag"):
            plantou_ok += 1

        # f) negativo reintroduzido
        if RE_NEGATIVO.search(str(s.get("action", ""))) or RE_NEGATIVO.search(
                " ".join(str(p.get("texto", "")) for p in planos)):
            erros.append("[%s] lista de negativos no prompt: em cfg 1 nao ha ramo negativo, "
                         "a lista vira conceito." % i)

    n = len(shots)

    # som bucal MODERADO: não é obrigatório em todo clipe, mas o episódio não pode
    # ficar sem nenhum (é o gatilho do riso). Alvo: pelo menos 1 a cada 3 clipes.
    if boca_ok == 0:
        erros.append("som bucal: nenhum clipe tem suspiro/resfolego/grunhido - "
                     "o gatilho do riso nao existe no episodio.")
    elif boca_ok < max(1, n // 3):
        avisos.append("som bucal em %d/%d clipes - alvo moderado: pelo menos 1 a cada 3 "
                      "(nao precisa ser em todos)." % (boca_ok, n))
    if transicao_ok == n:
        checks.append("transicao fisica com contato + transformacao nos planos")

    nota = 0
    if cortes_ok == n:
        nota += 4; checks.append("corte datado dentro de todos os clipes")
    if reacao_ok == n:
        nota += 2; checks.append("reacao de corpo inteiro em todos")
    if som_ok >= max(1, n - 1):
        nota += 2; checks.append("som com corpo (eventos concretos)")
    if plantou_ok == n:
        nota += 1; checks.append("objeto de gag nomeado")
    # v5.2: o cliente nao e sempre o militar — o ep diz quem e (padre, sindico...).
    palavras_cli = ["client", "cliente", "military boot", "uniformed"]
    nome_cli = str(ep.get("cliente", "")).strip().lower()
    palavras_cli += [w for w in re.split(r"[\s/]+", nome_cli) if len(w) >= 4]
    RE_CLIENTE_EP = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in dict.fromkeys(palavras_cli)) + r")\b", re.I)
    cliente = any(RE_CLIENTE_EP.search(str(p.get("texto", ""))) for p in (shots[0].get("planos") or []))
    cliente_fim = any(RE_CLIENTE_EP.search(str(p.get("texto", ""))) for p in (shots[-1].get("planos") or []))
    if cliente and cliente_fim:
        nota += 1; checks.append("cliente abre e fecha o episodio")
    else:
        avisos.append("o cliente nao aparece no 1o e no ultimo clipe - sem fecho.")
    if n < 3:
        nota = min(nota, 6)

    # g) CADEIA DE ESTADO (P0-1): estado_in(N) deve casar com estado_out(N-1).
    #    A v3 comparava o clipe com ele mesmo e contava OK quando DIFERIA; a v4
    #    simplesmente não checava. Aqui a corrente é real e bloqueante.
    def _norm(t):
        return " ".join(t.lower().strip().rstrip(".").split())

    cadeia_ok = 0
    prev_out = None
    for s in shots:
        i = s.get("n", "?")
        ei = _norm(str(s.get("estado_in", "")))
        eo = _norm(str(s.get("estado_out", "")))
        if not ei or not eo:
            erros.append("[%s] falta estado_in/estado_out - a cadeia de continuidade "
                         "nao pode ser validada." % i)
        elif prev_out is not None and ei != prev_out:
            erros.append("[%s] QUEBRA DE CADEIA: estado_in nao casa com o estado_out do "
                         "clipe anterior.\n     estado_out(N-1): %s\n     estado_in(N)   : %s"
                         % (i, prev_out, ei))
        else:
            cadeia_ok += 1
        prev_out = eo
    if cadeia_ok == n:
        checks.append("cadeia de estado emendada (estado_out N-1 == estado_in N)")

    # ── CHECKS CAUSAIS (v4.2) ────────────────────────────────────────────────
    # h) registro de props: todo objeto_gag[N] deve estar plantado (plantado <= N)
    plantados = ep.get("objetos_plantados") or []
    for s in shots:
        i = s.get("n", "?")
        og = str(s.get("objeto_gag", "")).strip().lower()
        if not og:
            continue
        if not any((og in po or po in og)
                   and int(p.get("plantado_no_clipe", 999)) <= int(i)
                   for p in plantados
                   for po in [str(p.get("objeto", "")).lower()]):
            # CONSERTO 7 (auditoria 21/11): plantio era AVISO e nao bloqueava —
            # promovido a ERRO: objeto que nasce do nada e defeito de contrato.
            erros.append("[%s] objeto_gag '%s' nao esta no registro objetos_plantados "
                         "(com plantado <= %s) - objeto pode nascer do nada." % (i, og, i))

    # i) callback + degrau_final no ULTIMO clipe (o fecho precisa existir)
    if shots:
        ult = shots[-1]
        fecho = " ".join([str(ult.get("estado_out", ""))] +
                         [str(p.get("texto", "")) for p in (ult.get("planos") or [])]).lower()
        cb = str(ep.get("callback_object", "")).strip().lower()
        og_ult = str(ult.get("objeto_gag", "")).strip().lower()
        if cb and cb not in fecho and cb not in og_ult and og_ult not in cb:
            # CONSERTO 7: callback ausente era AVISO — promovido a ERRO (fecho).
            erros.append("callback_object '%s' nao aparece no ultimo clipe - o payoff "
                         "da assinatura ficou no papel." % cb)
        if not str(ep.get("degrau_final", "")).strip():
            erros.append("episodio sem degrau_final - a escada nao tem topo.")

    # j) fisica distinta (cardapio tem 7; repetir e tique)
    fis = [str(s.get("fisica", "")).strip().lower() for s in shots if s.get("fisica")]
    dup = sorted({f for f in fis if fis.count(f) > 1})
    if dup:
        avisos.append("fisica repetida: %s - o cardapio tem 7 primitivas, varie." % ", ".join(dup))

    # k) herda_de (causa visivel): o objeto do clipe N nasce do clipe N-1
    for idx, s in enumerate(shots):
        i = s.get("n", "?")
        if idx == 0:
            continue  # o primeiro clipe nao herda de ninguem
        hd = str(s.get("herda_de", "")).strip().lower()
        if not hd:
            erros.append("[%s] sem 'herda_de' - declare de qual objeto/estado do clipe "
                          "anterior esta gag nasce (causa visivel)." % i)
            continue
        ei = str(s.get("estado_in", "")).lower()
        og_prev = str(shots[idx - 1].get("objeto_gag", "")).lower()
        if hd in ei or hd in og_prev or og_prev in hd:
            continue
        erros.append("[%s] herda_de '%s' nao aparece nem no estado_in nem no objeto_gag "
                      "do clipe anterior - causa pode estar invisivel." % (i, hd))

    # l) ARCO: repeticao com variacao (a mesma gag/mecanismo volta escalando)
    if len(shots) >= 6:
        arc_ok = False
        for a in range(len(shots)):
            for b in range(a + 1, len(shots)):
                oa = str(shots[a].get("objeto_gag", "")).strip().lower()
                ob = str(shots[b].get("objeto_gag", "")).strip().lower()
                fa = str(shots[a].get("fisica", "")).strip().lower()
                fb = str(shots[b].get("fisica", "")).strip().lower()
                if oa and (oa in ob or ob in oa) and fa != fb:
                    arc_ok = True
                    break
            if arc_ok:
                break
        if arc_ok:
            checks.append("arco de repeticao com variacao (mesmo objeto, fisica diferente)")
        else:
            erros.append("sem arco: nenhuma gag volta com fisica diferente - a serie e "
                          "gambiarra que escala, nao acidente novo a cada clipe.")

    # ── CÉREBRO DE COMÉDIA (canon zeca_joca_v1) ──────────────────────────────
    # m) começo/meio/fim + causa → efeito → payoff declarados e coerentes.
    #    Legado (sem 'canon') recebe só aviso; o prompt v5 exige o canon em toda
    #    geração nova. Com o canon declarado, os campos são CONTRATO (erro).
    canon = str(ep.get("canon", "")).strip().lower()
    # teo_juca_v1 é a versão corrente; zeca_joca_v1 é legado (episódios antigos
    # já aprovados continuam válidos).
    versao_ok = bool(canon_comedia) and canon in ((canon_comedia.VERSAO,)
                                                  + getattr(canon_comedia, "VERSOES_LEGADO", ()))
    if not canon:
        avisos.append("CANON: episódio sem 'canon: %s' — o prompt v5 exige o "
                      "cérebro de comédia declarado (premissa_simples, solucao_errada, "
                      "escalada, payoff_visual, otimismo_final)."
                      % (canon_comedia.VERSAO if canon_comedia else "teo_juca_v1"))
    elif not versao_ok:
        erros.append("CANON: versão '%s' desconhecida — use canon: %s."
                     % (canon, canon_comedia.VERSAO if canon_comedia else "teo_juca_v1"))
    else:
        for campo in ("premissa_simples", "solucao_errada", "payoff_visual",
                      "otimismo_final"):
            if not str(ep.get(campo, "")).strip():
                erros.append("CANON: campo '%s' ausente — o arco começo→meio→fim precisa "
                             "declarar a tarefa, a solução errada, o payoff visual e o "
                             "orgulho final." % campo)
        esc = [str(x).strip().lower() for x in (ep.get("escalada") or [])
               if str(x).strip()]
        ordem_esc = {"objeto": 1, "parede": 2, "piso": 3, "teto": 4}
        min_deg = 1 if n <= 6 else 3
        if len(esc) < min_deg:
            erros.append("CANON: 'escalada' precisa de %d degrau(s) para %d clipes "
                         "(60 s: um degrau de superfície; 300 s: objeto→parede→piso→teto)."
                         % (min_deg, n))
        else:
            vals = [ordem_esc.get(e) for e in esc]
            if any(v is None for v in vals):
                erros.append("CANON: 'escalada' usa só objeto|parede|piso|teto "
                             "(recebido: %s)." % esc)
            elif vals != sorted(vals):
                erros.append("CANON: a escalada volta atrás (%s) — cada degrau deve "
                             "herdar do anterior." % esc)
        for s in shots:
            i = s.get("n", "?")
            for campo in ("causa", "efeito", "payoff", "escala"):
                if not str(s.get(campo, "")).strip():
                    erros.append("CANON [%s]: campo '%s' ausente — o clipe precisa da "
                                 "corrente causa→efeito→payoff." % (i, campo))
            e = str(s.get("escala", "")).strip().lower()
            if e and e not in ordem_esc:
                erros.append("CANON [%s]: escala '%s' inválida (objeto|parede|piso|teto)."
                             % (i, e))
        if versao_ok and not any("CANON" in x for x in erros):
            checks.append("cérebro de comédia completo (causa→efeito→payoff + payoff visual)")

    if nota < 7:
        erros.append("NOTA DE MONTAGE %d/10: o episodio nao tem ritmo (minimo 7)." % nota)
    return {"erros": erros, "avisos": avisos, "nota": nota, "checks": checks}
