from datetime import datetime
import json
import os
import random
import re
import unicodedata
from typing import Dict, List, Optional, Set, Tuple

PROGRESS_FILE = "spanish2_progress.json"
REPORT_FILE = "spanish2_report.txt"


class InvalidInputError(ValueError):
    """Raised when user input does not match an expected option or format."""


class Question:
    def __init__(self, prompt: str, answers: List[str], hint: str, topic_title: str = ""):
        try:
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("Question prompt must be a non-empty string.")
            if not isinstance(answers, (list, tuple)) or len(answers) == 0:
                raise ValueError("Question must include at least one accepted answer.")
            cleaned_answers = [str(a) for a in answers if a is not None and str(a).strip()]
            if not cleaned_answers:
                raise ValueError("Question answers cannot all be blank.")
            self.prompt = prompt
            self.answers = cleaned_answers
            self.hint = str(hint) if hint is not None else ""
            self.topic_title = str(topic_title) if topic_title is not None else ""
        except Exception as exc:
            raise ValueError(f"Failed to initialize Question: {exc}") from exc


class Topic:
    def __init__(self, section: str, title: str, learn_text: str, questions: List[Question]):
        try:
            if section not in ("grammar", "words"):
                raise ValueError(f"Invalid section: {section!r}")
            if not isinstance(title, str) or not title.strip():
                raise ValueError("Topic title must be a non-empty string.")
            valid_questions = [q for q in (questions or []) if isinstance(q, Question)]
            for q in valid_questions:
                if not q.topic_title:
                    q.topic_title = title
            self.section = section
            self.title = title
            self.learn_text = str(learn_text) if learn_text is not None else ""
            self.questions = valid_questions
        except Exception as exc:
            raise ValueError(f"Failed to initialize Topic: {exc}") from exc


TOPICS: List[Topic] = [
    # ==================== GRAMMAR TOPICS (27 TOPICS x 8 QUESTIONS) ====================
    Topic(
        section="grammar",
        title="1. Ser",
        learn_text=(
            "DETAILED FORMATION — El verbo Ser (Repaso A & Ch. 1)\n"
            "1. Present Tense Forms:\n"
            "   - yo soy | tú eres | él/ella/ud. es | nosotros somos | vosotros sois | ellos/ellas/uds. son\n"
            "2. Uses (DOCTOR):\n"
            "   - Description/traits ('¿Cómo eres? Soy alto'), Origin ('¿De dónde eres?'),\n"
            "     Characteristics, Time/dates ('Son las tres'), Occupation, Relationships/possession."
        ),
        questions=[
            Question("Conjugate 'ser' for 'tú' (present tense):", ["eres", "tu eres", "tú eres"], "Starts with e-."),
            Question("Complete: 'Nosotros ____ de California.'", ["somos"], "Nosotros form of ser."),
            Question("Complete: '¿Qué hora ____?' (singular time question)", ["es"], "Fixed singular question."),
            Question("Conjugate 'ser' for 'yo' (present tense):", ["soy", "yo soy"], "Three-letter form ending in -oy."),
            Question("Complete: 'Ellos ____ mis primos de Madrid.'", ["son"], "Ellos form of ser."),
            Question("Complete: '____ las cuatro y media de la tarde.'", ["son"], "Plural hours (2-12) take son."),
            Question("Complete: 'La maleta ____ de cuero negro.' (material)", ["es"], "Material/origin uses singular ser."),
            Question("Complete: '¿Quiénes ____ los pasajeros en la puerta 4?'", ["son"], "Plural subject -> son."),
        ],
    ),
    Topic(
        section="grammar",
        title="2. Estar",
        learn_text=(
            "DETAILED FORMATION — El verbo Estar (Repaso C & Ch. 1)\n"
            "1. Present Tense Forms:\n"
            "   - yo estoy | tú estás | él/ella/ud. está | nosotros estamos | vosotros estáis | ellos/ellas/uds. están\n"
            "2. Uses (PLACE):\n"
            "   - Position, Location ('El tren está en el andén'), Action (present progressive),\n"
            "     Condition (health/physical state), Emotion ('Estoy contento')."
        ),
        questions=[
            Question("Conjugate 'estar' for 'yo' (present tense):", ["estoy", "yo estoy"], "Ends in -oy."),
            Question("Complete: 'El equipaje ____ en el mostrador.'", ["esta", "está"], "Location uses estar (singular)."),
            Question("Complete: '¿Cómo ____ (estar) ustedes hoy?'", ["estan", "están"], "Ustedes form of estar."),
            Question("Complete: 'Nosotros ____ muy contentos con el viaje.'", ["estamos"], "Nosotros form has no accent."),
            Question("Complete: '¿Dónde ____ (estar) tú ahora mismo?'", ["estas", "estás"], "Tú form of estar."),
            Question("Complete: 'Las puertas de salida ____ al final del pasillo.'", ["estan", "están"], "Plural location -> están."),
            Question("Complete: 'Mi abuela ____ enferma con gripe hoy.'", ["esta", "está"], "Health condition -> está."),
            Question("Complete: 'Yo ____ esperando el tren en el andén.'", ["estoy"], "Auxiliary for present progressive (yo)."),
        ],
    ),
    Topic(
        section="grammar",
        title="3. Ser vs. Estar",
        learn_text=(
            "DETAILED FORMATION — Ser vs. Estar Contrast (Repaso A, C & Ch. 1)\n"
            "1. SER = permanent/defining traits, origin, identity, time, material.\n"
            "2. ESTAR = physical location, temporary moods/conditions, health, progressive actions.\n"
            "   - Contrast: 'La manzana es verde' (green variety) vs. 'La manzana está verde' (unripe)."
        ),
        questions=[
            Question("Choose ser or estar (conjugated): '¿De dónde ____ tú?'", ["eres"], "Origin -> ser (tú)."),
            Question("Choose ser or estar (conjugated): 'Hoy yo ____ muy cansado.'", ["estoy"], "Temporary state -> estar (yo)."),
            Question("Choose ser or estar (conjugated): 'Mi hermana ____ médica.'", ["es"], "Occupation -> ser (ella)."),
            Question("Choose ser or estar (conjugated): 'El aeropuerto ____ lejos de la ciudad.'", ["esta", "está"], "Physical location always uses estar."),
            Question("Choose ser or estar (conjugated): 'La fiesta ____ en la casa de Ana.'", ["es"], "Event location uses ser!"),
            Question("Choose ser or estar (conjugated): 'La sopa ____ muy fría hoy.' (temperature condition)", ["esta", "está"], "Condition/temperature -> estar."),
            Question("Choose ser or estar (conjugated): 'Los estudiantes ____ inteligentes y trabajadores.'", ["son"], "Inherent traits -> ser."),
            Question("Choose ser or estar (conjugated): 'Nosotros ____ leyendo el horario.'", ["estamos"], "Progressive action -> estar."),
        ],
    ),
    Topic(
        section="grammar",
        title="4. Tener",
        learn_text=(
            "DETAILED FORMATION — El verbo Tener (Repaso A)\n"
            "1. Present Tense Forms (e -> ie in boot + -go in yo):\n"
            "   - yo tengo | tú tienes | él/ella/ud. tiene | nosotros tenemos | vosotros tenéis | ellos/uds. tienen\n"
            "2. Idioms: tener años (age), tener que + infinitive (to have to), tener frío/calor/hambre/sed/prisa."
        ),
        questions=[
            Question("Conjugate 'tener' for 'yo' (present tense):", ["tengo", "yo tengo"], "Starts with teng-."),
            Question("Complete: 'Nosotros ____ que abordar el avión.'", ["tenemos"], "Nosotros form of tener."),
            Question("Complete: 'Elisa ____ quince años.'", ["tiene"], "Él/ella/ud. form of tener."),
            Question("Complete: '¿____ tú el pasaporte en la mochila?'", ["tienes"], "e -> ie in tú form."),
            Question("Complete: 'Los pasajeros ____ mucha prisa.'", ["tienen"], "Ellos form of tener."),
            Question("Translate idiom: 'I am cold' using tener:", ["tengo frio", "tengo frío", "yo tengo frio", "yo tengo frío"], "tener + frío."),
            Question("Complete: 'Nosotros ____ hambre después de caminar.'", ["tenemos"], "tener + hambre (nosotros)."),
            Question("Translate: 'They have to check their luggage' -> 'Ellos ____ que facturar el equipaje.'", ["tienen"], "tener que + infinitive."),
        ],
    ),
    Topic(
        section="grammar",
        title="5. Ir",
        learn_text=(
            "DETAILED FORMATION — El verbo Ir (Repaso B)\n"
            "1. Present Tense Forms:\n"
            "   - yo voy | tú vas | él/ella/ud. va | nosotros vamos | vosotros vais | ellos/ellas/uds. van\n"
            "2. Near Future: 'ir + a + infinitive' ('Voy a comprar un boleto')."
        ),
        questions=[
            Question("Conjugate 'ir' for 'yo' (present tense):", ["voy", "yo voy"], "Starts with v-."),
            Question("Complete: 'Nosotros ____ a viajar en tren.'", ["vamos"], "Nosotros form of ir."),
            Question("Complete: '¿Adónde ____ tú mañana?'", ["vas"], "Tú form of ir."),
            Question("Complete: 'El tren ____ directamente a Madrid.'", ["va"], "Él/ella/ud. form of ir."),
            Question("Complete: 'Mis padres ____ de vacaciones a la playa.'", ["van"], "Ellos form of ir."),
            Question("Translate using ir + a: 'I am going to swim' -> 'Yo ____ ____ nadar.'", ["voy a"], "voy + a + infinitive."),
            Question("Complete: '¿____ ustedes al aeropuerto en taxi?'", ["van"], "Ustedes form of ir."),
            Question("Complete: 'Ella ____ a comprar un billete de ida y vuelta.'", ["va"], "Ella form of ir."),
        ],
    ),
    Topic(
        section="grammar",
        title="6. Saber",
        learn_text=(
            "DETAILED FORMATION — El verbo Saber (Repaso E & Ch. 1)\n"
            "1. Present Tense Forms (irregular yo):\n"
            "   - yo sé | tú sabes | él/ella/ud. sabe | nosotros sabemos | vosotros sabéis | ellos/uds. saben\n"
            "2. Uses: Knowing facts, information, or how to do something ('saber + infinitive')."
        ),
        questions=[
            Question("Conjugate 'saber' for 'yo' (present tense):", ["se", "sé", "yo se", "yo sé"], "Irregular yo form with accent."),
            Question("Complete: '¿Tú ____ hablar español?'", ["sabes"], "Know how to do something -> sabes."),
            Question("Complete: 'Ellos no ____ a qué hora sale el vuelo.'", ["saben"], "Ellos form of saber."),
            Question("Complete: 'Nosotros ____ dónde está la puerta de salida.'", ["sabemos"], "Nosotros form of saber."),
            Question("Complete: 'El agente ____ el número del asiento.'", ["sabe"], "Él/ella/ud. form of saber."),
            Question("Complete: 'Yo no ____ esquiar muy bien.'", ["se", "sé"], "Know how to ski -> yo sé."),
            Question("Complete: '¿____ ustedes cuánto cuesta la tarifa?'", ["saben"], "Ustedes form of saber."),
            Question("Which verb means 'to know a fact or how to do something' (saber or conocer)?", ["saber"], "Infinitive form."),
        ],
    ),
    Topic(
        section="grammar",
        title="7. Conocer",
        learn_text=(
            "DETAILED FORMATION — El verbo Conocer (Repaso E & Ch. 1)\n"
            "1. Present Tense Forms (-zco in yo):\n"
            "   - yo conozco | tú conoces | él/ella/ud. conoce | nosotros conocemos | vosotros conocéis | ellos/uds. conocen\n"
            "2. Uses: Being familiar with a person (use personal 'a'), place, or subject."
        ),
        questions=[
            Question("Conjugate 'conocer' for 'yo' (present tense):", ["conozco", "yo conozco"], "Ends in -zco."),
            Question("Complete: 'Nosotros ____ bien la ciudad de Madrid.'", ["conocemos"], "Nosotros form of conocer."),
            Question("Complete: '¿____ tú a mi hermano?'", ["conoces"], "Tú form of conocer."),
            Question("Complete: 'Yo ____ a la profesora de español.'", ["conozco"], "Familiar with a person -> conozco."),
            Question("Complete: 'Mis amigos ____ muchos restaurantes buenos.'", ["conocen"], "Ellos form of conocer."),
            Question("Complete: 'Ella ____ muy bien el parque nacional.'", ["conoce"], "Ella form of conocer."),
            Question("Which preposition goes before a specific person after 'conocer' ('Conozco ___ Ana')?", ["a"], "Personal 'a'."),
            Question("Which verb means 'to be acquainted with a person or place' (saber or conocer)?", ["conocer"], "Infinitive form."),
        ],
    ),
    Topic(
        section="grammar",
        title="8. Regular Present Tense Verbs",
        learn_text=(
            "DETAILED FORMATION — Regular Present Tense Verbs (Repaso B, Ch. 1)\n"
            "1. Endings:\n"
            "   - -ar: -o, -as, -a, -amos, -áis, -an (esperar -> esperamos)\n"
            "   - -er: -o, -es, -e, -emos, -éis, -en (comer -> come)\n"
            "   - -ir: -o, -es, -e, -imos, -ís, -en (vivir -> vivo)"
        ),
        questions=[
            Question("Conjugate regular -ar verb 'esperar' for 'nosotros':", ["esperamos"], "Stem esper- + -amos."),
            Question("Conjugate regular -er verb 'comer' for 'él / ella / usted':", ["come"], "Stem com- + -e."),
            Question("Conjugate regular -ir verb 'vivir' for 'yo':", ["vivo", "yo vivo"], "Stem viv- + -o."),
            Question("Complete: 'Ellos ____ (viajar) a Perú cada verano.'", ["viajan"], "-ar ending for ellos."),
            Question("Complete: '¿Dónde ____ (vivir) ustedes?'", ["viven"], "-ir ending for ustedes."),
            Question("Complete: 'Nosotros ____ (aprender) vocabulario nuevo.'", ["aprendemos"], "-er ending for nosotros."),
            Question("Complete: 'Tú ____ (escribir) muchos mensajes.'", ["escribes"], "-ir ending for tú."),
            Question("Complete: 'Nosotros ____ (asistir) a la clase de español.'", ["asistimos"], "-ir ending for nosotros."),
        ],
    ),
    Topic(
        section="grammar",
        title="9. Stem-Changing Verbs",
        learn_text=(
            "DETAILED FORMATION — Stem-Changing Verbs / Boot Verbs (Repaso D, Ch. 2)\n"
            "1. Stem vowel changes in all forms EXCEPT nosotros & vosotros:\n"
            "   - e -> ie: empezar, pensar, perder, cerrar, preferir, querer\n"
            "   - o -> ue: volver, poder, encontrar, dormir\n"
            "   - u -> ue: jugar (juego, juegas, juega, jugamos, jugáis, juegan)"
        ),
        questions=[
            Question("Conjugate 'jugar' (u -> ue) for 'yo':", ["juego", "yo juego"], "u -> ue."),
            Question("Conjugate 'perder' (e -> ie) for 'tú':", ["pierdes", "tu pierdes"], "e -> ie + -es."),
            Question("Conjugate 'dormir' (o -> ue) for 'nosotros':", ["dormimos"], "No stem change in nosotros!"),
            Question("Complete: 'Ella ____ (preferir, e->ie) viajar en tren.'", ["prefiere"], "e -> ie for ella."),
            Question("Complete: '¿____ (poder, o->ue) ustedes ayudarme?'", ["pueden"], "o -> ue for ustedes."),
            Question("Complete: 'Nosotros ____ (jugar, u->ue) al básquetbol.'", ["jugamos"], "No stem change in nosotros!"),
            Question("Complete: 'Yo ____ (querer, e->ie) comprar un boleto.'", ["quiero"], "e -> ie for yo."),
            Question("Complete: 'El vuelo ____ (volver, o->ue) a las nueve.'", ["vuelve"], "o -> ue for él/ella."),
        ],
    ),
    Topic(
        section="grammar",
        title="10. Verbs with G in Yo Form",
        learn_text=(
            "DETAILED FORMATION — '-Go' Verbs in the Yo Form (Ch. 1)\n"
            "1. Core Verbs:\n"
            "   - hacer -> hago | poner -> pongo | salir -> salgo | traer -> traigo\n"
            "   - venir -> vengo | oír -> oigo | caer -> caigo | decir -> digo | tener -> tengo"
        ),
        questions=[
            Question("Give the 'yo' present-tense form of 'hacer':", ["hago", "yo hago"], "Ends in -go."),
            Question("Give the 'yo' present-tense form of 'traer':", ["traigo", "yo traigo"], "Starts with traig-."),
            Question("Give the 'yo' present-tense form of 'venir':", ["vengo", "yo vengo"], "Starts with veng-."),
            Question("Give the 'yo' present-tense form of 'poner':", ["pongo", "yo pongo"], "Starts with pong-."),
            Question("Give the 'yo' present-tense form of 'salir':", ["salgo", "yo salgo"], "Starts with salg-."),
            Question("Give the 'yo' present-tense form of 'oír':", ["oigo", "yo oigo"], "Starts with oig-."),
            Question("Give the 'yo' present-tense form of 'caer':", ["caigo", "yo caigo"], "Starts with caig-."),
            Question("Complete: '¿Qué ____ (hacer) tú en el aeropuerto?' (careful: tú form!)", ["haces"], "Regular -er ending in tú."),
        ],
    ),
    Topic(
        section="grammar",
        title="11. Present Progressive",
        learn_text=(
            "DETAILED FORMATION — El presente progresivo (Ch. 1)\n"
            "1. Formula: ESTAR (conjugated) + present participle (-ando / -iendo / -yendo).\n"
            "2. Vowel stems take -yendo: leer -> leyendo, traer -> trayendo, oír -> oyendo."
        ),
        questions=[
            Question("Give the present participle of 'leer':", ["leyendo"], "Vowel stem -> -yendo."),
            Question("Give the present participle of 'traer':", ["trayendo"], "Vowel stem -> -yendo."),
            Question("Complete: 'Nosotros ____ ____ (esperar) el avión.'", ["estamos esperando"], "estar + esperando."),
            Question("Give the present participle of 'oír':", ["oyendo"], "Vowel stem -> -yendo."),
            Question("Complete: 'Yo ____ ____ (comer) en el coche comedor.'", ["estoy comiendo"], "estoy + comiendo."),
            Question("Complete: 'Ellos ____ ____ (subir) al tren ahora.'", ["estan subiendo", "están subiendo"], "están + subiendo."),
            Question("Give the present participle of 'dormir' (irregular o->u):", ["durmiendo"], "o -> u in -ir stem-changing participle."),
            Question("Complete: '¿Qué ____ ____ (hacer) tú?'", ["estas haciendo", "estás haciendo"], "estás + haciendo."),
        ],
    ),
    Topic(
        section="grammar",
        title="12. Reflexive Verbs",
        learn_text=(
            "DETAILED FORMATION — Verbos reflexivos regulares (Ch. 2)\n"
            "1. Reflexive Pronouns: me, te, se, nos, os, se.\n"
            "2. Use definite articles with body parts/clothing: 'Me cepillo los dientes'."
        ),
        questions=[
            Question("Complete: 'Yo ____ ____ (levantarse) a las seis.'", ["me levanto"], "Pronoun 'me' + levanto."),
            Question("Complete: 'Nosotros ____ ____ (lavarse) las manos.'", ["nos lavamos"], "Pronoun 'nos' + lavamos."),
            Question("Complete: 'Ella ____ ____ (peinarse) frente al espejo.'", ["se peina"], "Pronoun 'se' + peina."),
            Question("Complete: 'Tú ____ ____ (cepillarse) los dientes.'", ["te cepillas"], "Pronoun 'te' + cepillas."),
            Question("Complete: 'Ellos ____ ____ (quitarse) las chaquetas.'", ["se quitan"], "Pronoun 'se' + quitan."),
            Question("Complete: 'Yo voy a ____ (lavarme / me lavar) el pelo.'", ["lavarme"], "Attach pronoun to infinitive."),
            Question("Which word completes 'Me lavo ___ cara' (la or mi)?", ["la"], "Use definite article with body parts."),
            Question("Complete: 'Ustedes ____ ____ (estirarse) por la mañana.'", ["se estiran"], "Pronoun 'se' + estiran."),
        ],
    ),
    Topic(
        section="grammar",
        title="13. Stem-Changing Reflexive Verbs",
        learn_text=(
            "DETAILED FORMATION — Verbos reflexivos de cambio radical (Ch. 2)\n"
            "1. Key Ch. 2 Stem-Changing Reflexives (no stem change in nosotros/vosotros):\n"
            "   - acostarse (o -> ue): me acuesto, te acuestas, se acuesta, nos acostamos, se acuestan\n"
            "   - dormirse (o -> ue): me duermo, se duerme, nos dormimos\n"
            "   - despertarse (e -> ie): me despierto, te despiertas, nos despertamos\n"
            "   - sentarse (e -> ie): me siento | divertirse (e -> ie): me divierto"
        ),
        questions=[
            Question("Complete: 'Ellos ____ ____ (acostarse, o->ue) tarde.'", ["se acuestan"], "se + acuestan."),
            Question("Complete: '¿A qué hora ____ ____ (despertarse, e->ie) tú?'", ["te despiertas"], "te + despiertas."),
            Question("Complete: 'Nosotros ____ ____ (divertirse, e->ie) en el campamento.'", ["nos divertimos"], "No stem change in nosotros!"),
            Question("Complete: 'Yo ____ ____ (dormirse, o->ue) en el avión.'", ["me duermo"], "me + duermo."),
            Question("Complete: 'Ella ____ ____ (sentarse, e->ie) en el pasillo.'", ["se sienta"], "se + sienta."),
            Question("Complete: 'Nosotros ____ ____ (acostarse, o->ue) temprano.'", ["nos acostamos"], "No stem change in nosotros!"),
            Question("Complete: 'Yo ____ ____ (despertarse, e->ie) a las siete.'", ["me despierto"], "me + despierto."),
            Question("Complete: 'Los niños ____ ____ (dormirse, o->ue) rápido.'", ["se duermen"], "se + duermen."),
        ],
    ),
    Topic(
        section="grammar",
        title="14. Possessive Adjectives",
        learn_text=(
            "DETAILED FORMATION — Adjetivos posesivos (Repaso A)\n"
            "1. Forms: mi/mis, tu/tus, su/sus, nuestro/a/os/as, vuestro/a/os/as.\n"
            "2. Agree with the noun possessed, NOT the owner ('sus libros' = his/her/their books)."
        ),
        questions=[
            Question("Complete: 'Nosotros tenemos una casa. ____ casa es grande.'", ["nuestra"], "Feminine singular 'our'."),
            Question("Complete: 'Yo tengo dos maletas. ____ maletas son negras.'", ["mis"], "Plural 'my'."),
            Question("Complete: 'Mi tío tiene hijos. ____ hijos son mis primos.'", ["sus"], "Plural 'his'."),
            Question("Complete: 'Tú tienes un pasaporte. ¿Dónde está ____ pasaporte?'", ["tu"], "Singular 'your' (no accent)."),
            Question("Complete: 'Nosotros tenemos tres boletos. ____ boletos están aquí.'", ["nuestros"], "Masculine plural 'our'."),
            Question("Complete: 'Ella tiene una mochila. ____ mochila es azul.'", ["su"], "Singular 'her'."),
            Question("Complete: 'Nosotros tenemos dos hermanas. ____ hermanas viven en Texas.'", ["nuestras"], "Feminine plural 'our'."),
            Question("Complete: 'Tú tienes unos zapatos nuevos. ____ zapatos son caros.'", ["tus"], "Plural 'your'."),
        ],
    ),
    Topic(
        section="grammar",
        title="15. Direct Object Pronouns",
        learn_text=(
            "DETAILED FORMATION — Pronombres de objeto directo (Repaso C)\n"
            "1. Forms (answer 'who?' or 'what?'): me, te, lo, la, nos, os, los, las.\n"
            "2. Placement: Before conjugated verb ('La facturo') or attached to infinitive ('Voy a facturarla')."
        ),
        questions=[
            Question("Which direct object pronoun replaces 'la maleta'?", ["la"], "Feminine singular."),
            Question("Which direct object pronoun replaces 'los boletos'?", ["los"], "Masculine plural."),
            Question("Which direct object pronoun replaces 'el pasaporte'?", ["lo"], "Masculine singular."),
            Question("Which direct object pronoun replaces 'las tarjetas de embarque'?", ["las"], "Feminine plural."),
            Question("Rewrite replacing 'el equipaje': 'Yo ____ facturo en el mostrador.'", ["lo"], "el equipaje -> lo."),
            Question("Which direct object pronoun means 'us'?", ["nos"], "First-person plural."),
            Question("Complete: '¿Tienes la carpa? Sí, ____ tengo.'", ["la"], "la carpa -> la."),
            Question("Complete: 'El revisor mira los billetes -> El revisor ____ mira.'", ["los"], "los billetes -> los."),
        ],
    ),
    Topic(
        section="grammar",
        title="16. Indirect Object Pronouns",
        learn_text=(
            "DETAILED FORMATION — Pronombres de objeto indirecto (Repaso F)\n"
            "1. Forms (answer 'to whom?' or 'for whom?'): me, te, le, nos, os, les.\n"
            "2. Note: 'le/les' changes to 'se' when followed by 'lo/la/los/las'."
        ),
        questions=[
            Question("Which indirect object pronoun fits 'A Ana ____ doy el boleto'?", ["le"], "Singular third-person."),
            Question("Which indirect object pronoun fits 'A mis padres ____ escribo una carta'?", ["les"], "Plural third-person."),
            Question("What does 'le' change to before 'lo' (e.g., '____ lo doy')?", ["se"], "Avoids double-L sound."),
            Question("Complete: 'El agente ____ da la tarjeta de embarque a mí.'", ["me"], "To me -> me."),
            Question("Complete: 'La profesora ____ explica la lección a nosotros.'", ["nos"], "To us -> nos."),
            Question("Complete: '¿Qué ____ compras tú a tu hermano?'", ["le"], "To your brother (sg.) -> le."),
            Question("Complete: 'Yo ____ digo la verdad a ustedes.'", ["les"], "To you all (plural) -> les."),
            Question("Complete: '¿El médico ____ da una receta a ti?'", ["te"], "To you (tú) -> te."),
        ],
    ),
    Topic(
        section="grammar",
        title="17. Pronouns After Prepositions",
        learn_text=(
            "DETAILED FORMATION — Pronombres después de una preposición (Ch. 3, p. 85)\n"
            "1. Forms: mí (accent), ti (no accent), usted, él, ella, nosotros(as), ustedes, ellos, ellas.\n"
            "2. Special 'con' forms: con + mí -> conmigo | con + ti -> contigo."
        ),
        questions=[
            Question("Give the special form for 'with me':", ["conmigo"], "Not 'con mí'."),
            Question("Give the special form for 'with you' (tú):", ["contigo"], "Not 'con ti'."),
            Question("Complete: 'Este regalo es para ____ (me).'", ["mi", "mí"], "Prepositional pronoun with accent."),
            Question("Complete: 'El boleto es para ____ (you, tú).' (no accent)", ["ti"], "Never carries an accent."),
            Question("Complete: '¿Quieres viajar ____ (with me) en tren?'", ["conmigo"], "con + mí."),
            Question("Complete: 'Sí, quiero ir ____ (with you, tú).'", ["contigo"], "con + ti."),
            Question("Complete: 'Nosotros compramos comida para ____ (them, fem.).'", ["ellas"], "Feminine plural prepositional pronoun."),
            Question("Complete: 'Según ____ (him), el tren sale a tiempo.'", ["el", "él"], "Masculine singular with accent."),
        ],
    ),
    Topic(
        section="grammar",
        title="18. Gustar",
        learn_text=(
            "DETAILED FORMATION — El verbo Gustar (Repaso D)\n"
            "1. Structure: (A + person) + me/te/le/nos/os/les + gusta (singular/infinitive) OR gustan (plural).\n"
            "2. Example: 'A mí me gusta viajar' | 'A ellos les gustan los trenes'."
        ),
        questions=[
            Question("Complete: 'A mí me ____ (gustar) viajar en avión.'", ["gusta"], "Infinitive subject -> singular."),
            Question("Complete: 'A mi hermana no le ____ (gustar) los vegetales.'", ["gustan"], "Plural subject -> gustan."),
            Question("Complete: '¿A ti te ____ (gustar) el fútbol?'", ["gusta"], "Singular noun -> gusta."),
            Question("Complete: 'A nosotros ____ gusta acampar en las montañas.'", ["nos"], "Indirect pronoun for nosotros."),
            Question("Complete: 'A ellos ____ gustan las vacaciones en la playa.'", ["les"], "Indirect pronoun for ellos."),
            Question("Complete: 'A Juan no le ____ (gustar) esperar en la fila.'", ["gusta"], "Infinitive -> gusta."),
            Question("Complete: '¿A ustedes les ____ (gustar) los deportes?'", ["gustan"], "Plural noun -> gustan."),
            Question("Complete: 'A mí ____ gustan los libros de bolsillo.'", ["me"], "Indirect pronoun for yo."),
        ],
    ),
    Topic(
        section="grammar",
        title="19. Interesar",
        learn_text=(
            "DETAILED FORMATION — El verbo Interesar (Repaso D)\n"
            "1. Works just like gustar:\n"
            "   - interesa + singular noun / infinitive ('Me interesa la historia').\n"
            "   - interesan + plural noun ('Nos interesan las ciencias')."
        ),
        questions=[
            Question("Complete: 'A nosotros nos ____ (interesar) las clases de español.'", ["interesan"], "Plural subject -> interesan."),
            Question("Complete: 'A ella le ____ (interesar) el arte moderno.'", ["interesa"], "Singular subject -> interesa."),
            Question("Complete: '¿A ustedes les ____ (interesar) los deportes?'", ["interesan"], "Plural subject -> interesan."),
            Question("Complete: 'A mí me ____ (interesar) aprender idiomas.'", ["interesa"], "Infinitive -> interesa."),
            Question("Complete: 'A los turistas les ____ (interesar) los museos.'", ["interesan"], "Plural noun -> interesan."),
            Question("Complete: '¿A ti te ____ (interesar) la geografía?'", ["interesa"], "Singular noun -> interesa."),
            Question("Complete: 'A mi padre ____ interesa leer el periódico.'", ["le"], "Indirect pronoun for mi padre."),
            Question("Complete: 'A nosotros nos ____ (interesar) viajar por tren.'", ["interesa"], "Infinitive -> interesa."),
        ],
    ),
    Topic(
        section="grammar",
        title="20. Aburrir",
        learn_text=(
            "DETAILED FORMATION — El verbo Aburrir (Repaso D)\n"
            "1. Works just like gustar:\n"
            "   - aburre + singular noun / infinitive ('Me aburre esperar en la fila').\n"
            "   - aburren + plural noun ('Les aburren las películas largas')."
        ),
        questions=[
            Question("Complete: 'A ellos les ____ (aburrir) el golf y el tenis.'", ["aburren"], "Compound plural subject -> aburren."),
            Question("Complete: 'A mí me ____ (aburrir) esperar en el aeropuerto.'", ["aburre"], "Infinitive subject -> aburre."),
            Question("Complete: 'A ti te ____ (aburrir) esos libros.'", ["aburren"], "Plural subject -> aburren."),
            Question("Complete: 'A ella le ____ (aburrir) la televisión.'", ["aburre"], "Singular subject -> aburre."),
            Question("Complete: 'A nosotros nos ____ (aburrir) las clases largas.'", ["aburren"], "Plural noun -> aburren."),
            Question("Complete: '¿A usted le ____ (aburrir) viajar en coche?'", ["aburre"], "Infinitive -> aburre."),
            Question("Complete: 'A los niños ____ aburre hacer la tarea.'", ["les"], "Indirect pronoun for los niños."),
            Question("Complete: 'A mí no me ____ (aburrir) los viajes en tren.'", ["aburren"], "Plural noun -> aburren."),
        ],
    ),
    Topic(
        section="grammar",
        title="21. Comparatives",
        learn_text=(
            "DETAILED FORMATION — Comparativos (Repaso E)\n"
            "1. Regular: más / menos + adjective/adverb + que ('más rápido que').\n"
            "2. Irregulars: bueno -> mejor | malo -> peor | grande -> mayor | pequeño -> menor."
        ),
        questions=[
            Question("Give the irregular comparative adjective for 'bueno':", ["mejor"], "Not 'más bueno'."),
            Question("Give the irregular comparative adjective for 'malo':", ["peor"], "Not 'más malo'."),
            Question("Complete: 'El avión es ____ rápido ____ el tren.' (faster than)", ["mas que", "más que"], "más ... que."),
            Question("Give the irregular comparative adjective for 'grande' (older):", ["mayor"], "Opposite of menor."),
            Question("Give the irregular comparative adjective for 'pequeño' (younger):", ["menor"], "Opposite of mayor."),
            Question("Complete: 'La maleta es ____ pesada que la mochila.' (more)", ["mas", "más"], "más + adjective + que."),
            Question("Complete: 'El autobús es ____ cómodo que el tren.' (less)", ["menos"], "menos + adjective + que."),
            Question("Complete: 'Mis notas son ____ (better) este semestre.'", ["mejores"], "Plural of mejor."),
        ],
    ),
    Topic(
        section="grammar",
        title="22. Superlatives",
        learn_text=(
            "DETAILED FORMATION — Superlativos (Repaso E)\n"
            "1. Formula: el / la / los / las + (noun) + más / menos + adjective + de.\n"
            "   - Example: 'Es la montaña más alta del país.'"
        ),
        questions=[
            Question("Complete the superlative: 'Es la clase ____ ____ (smallest) de todas.'", ["mas pequena", "más pequeña"], "más + pequeña."),
            Question("Which preposition introduces the group in a superlative ('the best OF all')?", ["de"], "Uses 'de', not 'en'."),
            Question("Complete: 'Juan es el ____ alto de la familia.' (tallest)", ["mas", "más"], "el más + adjective."),
            Question("Complete: 'Es el restaurante ____ caro de la ciudad.' (least)", ["menos"], "el menos + adjective."),
            Question("Complete: 'Son los mejores jugadores ____ equipo.' (of the -> contraction)", ["del"], "de + el = del."),
            Question("Complete: 'Esta estación es la ____ grande del país.' (most)", ["mas", "más"], "la más + adjective."),
            Question("Complete: 'Es el ____ libro de todos.' (best -> irregular)", ["mejor"], "el mejor + noun + de."),
            Question("Complete: 'Fue el ____ día de las vacaciones.' (worst -> irregular)", ["peor"], "el peor + noun + de."),
        ],
    ),
    Topic(
        section="grammar",
        title="23. Preterite Regular Verbs",
        learn_text=(
            "DETAILED FORMATION — Pretérito de verbos regulares (Repaso F)\n"
            "1. -ar endings: -é, -aste, -ó, -amos, -asteis, -aron\n"
            "2. -er / -ir endings: -í, -iste, -ió, -imos, -isteis, -ieron"
        ),
        questions=[
            Question("Conjugate 'comprar' in the preterite for 'yo':", ["compre", "compré"], "compr- + -é."),
            Question("Conjugate 'viajar' in the preterite for 'él / ella / usted':", ["viajo", "viajó"], "viaj- + -ó."),
            Question("Conjugate 'comer' in the preterite for 'tú':", ["comiste"], "com- + -iste."),
            Question("Conjugate 'salir' in the preterite for 'ellos':", ["salieron"], "sal- + -ieron."),
            Question("Conjugate 'nadar' in the preterite for 'nosotros':", ["nadamos"], "Same as present tense!"),
            Question("Conjugate 'escribir' in the preterite for 'yo':", ["escribi", "escribí"], "escrib- + -í."),
            Question("Conjugate 'facturar' in the preterite for 'tú':", ["facturaste"], "factur- + -aste."),
            Question("Conjugate 'beber' in the preterite for 'ella':", ["bebio", "bebió"], "beb- + -ió."),
        ],
    ),
    Topic(
        section="grammar",
        title="24. Preterite Irregular Verbs",
        learn_text=(
            "DETAILED FORMATION — Pretérito de verbos irregulares (Ch. 3 & Repaso F)\n"
            "1. No-accent endings (-e, -iste, -o, -imos, -isteis, -ieron) on irregular stems:\n"
            "   - hacer (hic- / hizo), querer (quis-), venir (vin-)\n"
            "   - poder (pud-), poner (pus-), saber (sup-)\n"
            "   - estar (estuv-), andar (anduv-), tener (tuv-)\n"
            "2. Ser / Ir: fui, fuiste, fue, fuimos, fuisteis, fueron."
        ),
        questions=[
            Question("Conjugate 'tener' in the preterite for 'yo':", ["tuve"], "uv-stem tuv- + -e."),
            Question("Conjugate 'hacer' in the preterite for 'él / ella / usted':", ["hizo"], "c -> z before -o."),
            Question("Conjugate 'ir' in the preterite for 'nosotros':", ["fuimos"], "Starts with fui-."),
            Question("Conjugate 'poder' in the preterite for 'yo':", ["pude"], "u-stem pud- + -e."),
            Question("Conjugate 'estar' in the preterite for 'ellos':", ["estuvieron"], "uv-stem estuv- + -ieron."),
            Question("Conjugate 'poner' in the preterite for 'tú':", ["pusiste"], "u-stem pus- + -iste."),
            Question("Conjugate 'venir' in the preterite for 'ella':", ["vino"], "i-stem vin- + -o."),
            Question("Conjugate 'saber' in the preterite for 'yo' (found out):", ["supe"], "u-stem sup- + -e."),
        ],
    ),
    Topic(
        section="grammar",
        title="25. Decir",
        learn_text=(
            "DETAILED FORMATION — El verbo Decir: Presente y Pretérito (Ch. 3)\n"
            "1. Present: digo, dices, dice, decimos, decís, dicen.\n"
            "2. Preterite: dije, dijiste, dijo, dijimos, dijisteis, dijeron (-eron after j)."
        ),
        questions=[
            Question("Conjugate 'decir' in the preterite for 'yo':", ["dije"], "j-stem dij- + -e."),
            Question("Conjugate 'decir' in the preterite for 'ellos':", ["dijeron"], "Ends in -eron (no 'i')."),
            Question("Conjugate 'decir' in the present tense for 'yo':", ["digo", "yo digo"], "-go verb in yo."),
            Question("Conjugate 'decir' in the preterite for 'tú':", ["dijiste"], "j-stem dij- + -iste."),
            Question("Conjugate 'decir' in the preterite for 'él / ella / usted':", ["dijo"], "j-stem dij- + -o."),
            Question("Conjugate 'decir' in the present tense for 'tú':", ["dices"], "e -> i stem change."),
            Question("Conjugate 'decir' in the present tense for 'nosotros':", ["decimos"], "No stem change in nosotros."),
            Question("Conjugate 'decir' in the preterite for 'nosotros':", ["dijimos"], "j-stem dij- + -imos."),
        ],
    ),
    Topic(
        section="grammar",
        title="26. Commands with Favor de",
        learn_text=(
            "DETAILED FORMATION — Mandatos con 'Favor de' (Ch. 2)\n"
            "1. Formula: 'Favor de' + infinitive ('Favor de sentarse', 'Favor de ayudarme')."
        ),
        questions=[
            Question("Complete: '____ ____ sentarse.' (Please sit down.)", ["favor de"], "Polite command starter."),
            Question("Translate politely: 'Please help me' using 'favor de' + ayudar + me:", ["favor de ayudarme"], "Attach 'me' to infinitive."),
            Question("Translate politely: 'Please show your passport' -> 'Favor de ____ su pasaporte.'", ["mostrar"], "Use infinitive after favor de."),
            Question("Translate politely: 'Please fasten your seatbelt' -> 'Favor de ____ el cinturón.'", ["abrochar"], "Infinitive verb 'to fasten'."),
            Question("Translate politely: 'Please get up' using 'favor de' + levantarse (tú):", ["favor de levantarte"], "Change se -> te on infinitive."),
            Question("Translate politely: 'Please wait in line' -> 'Favor de ____ cola.'", ["hacer"], "hacer cola = to wait in line."),
            Question("What verb form ALWAYS follows 'Favor de' (infinitive or conjugated)?", ["infinitive", "infinitivo"], "Unconjugated verb form."),
            Question("Translate politely: 'Please check your luggage' -> 'Favor de ____ su equipaje.'", ["facturar"], "Infinitive verb 'to check luggage'."),
        ],
    ),
    Topic(
        section="grammar",
        title="Bonus Grammar: Dar, Doler, Question Words & Contractions",
        learn_text=(
            "ADDITIONAL GRAMMAR REVIEW — Dar, Doler, Interrogatives & Contractions\n"
            "1. Dar: Present (doy, das, da, damos, dais, dan) | Preterite (di, diste, dio, dimos, disteis, dieron).\n"
            "2. Doler: 'Me duele la cabeza' (sg.) vs. 'Me duelen los pies' (pl.).\n"
            "3. Contractions: a + el = al | de + el = del.\n"
            "4. Question words: ¿qué?, ¿quién?, ¿dónde?, ¿adónde?, ¿cuándo?, ¿por qué?, ¿cómo?."
        ),
        questions=[
            Question("Conjugate 'dar' in the preterite for 'yo':", ["di", "yo di"], "No accent mark."),
            Question("Complete: 'A mí me ____ (doler) los pies.'", ["duelen"], "Plural body part -> duelen."),
            Question("Combine 'de + el' into the proper contraction:", ["del"], "de + el = del."),
            Question("Question word for 'where to' (destination): '¿____ vas?'", ["adonde", "adónde"], "a + dónde."),
            Question("Conjugate 'dar' in the present tense for 'yo':", ["doy", "yo doy"], "Ends in -oy."),
            Question("Complete: 'A ella le ____ (doler) la espalda.'", ["duele"], "Singular body part -> duele."),
            Question("Combine 'a + el' into the proper contraction:", ["al"], "a + el = al."),
            Question("Question word for 'why': '¿____ estás triste?'", ["por que", "por qué"], "Two words with accent."),
        ],
    ),

    # ==================== WORDS (VOCABULARY) TOPICS (13 TOPICS x 8 QUESTIONS) ====================
    Topic(
        section="words",
        title="1. Family & Friends",
        learn_text=(
            "VOCABULARY — Family & Friends (La familia y los amigos)\n"
            "  * los padres = parents | el padre = father | la madre = mother\n"
            "  * el hermano / la hermana = brother / sister\n"
            "  * el abuelo / la abuela = grandfather / grandmother\n"
            "  * el tío / la tía = uncle / aunt\n"
            "  * el primo / la prima = cousin\n"
            "  * el sobrino / la sobrina = nephew / niece\n"
            "  * los parientes = relatives | el/la amigo(a) = friend"
        ),
        questions=[
            Question("Spanish noun for 'relatives':", ["los parientes", "parientes"], "Starts with 'los par-'."),
            Question("Spanish noun for 'male cousin':", ["el primo", "primo"], "Starts with 'el prim-'."),
            Question("Spanish noun for 'nephew':", ["el sobrino", "sobrino"], "Starts with 'el sobr-'."),
            Question("Spanish noun for 'grandmother':", ["la abuela", "abuela"], "Starts with 'la ab-'."),
            Question("Spanish noun for 'aunt':", ["la tia", "la tía", "tia", "tía"], "Three letters with accent."),
            Question("Spanish noun for 'parents':", ["los padres", "padres"], "Masculine plural of padre."),
            Question("Spanish noun for 'niece':", ["la sobrina", "sobrina"], "Feminine of sobrino."),
            Question("Spanish noun for 'older sister' -> 'la ____ mayor':", ["hermana"], "Sister."),
        ],
    ),
    Topic(
        section="words",
        title="2. School",
        learn_text=(
            "VOCABULARY — School (La escuela y las clases)\n"
            "  * la clase = class | la tarea = homework | el examen = exam\n"
            "  * la nota / la calificación = grade\n"
            "  * el cuaderno = notebook | el libro = book | el lápiz = pencil\n"
            "  * la mochila = backpack | el/la profesor(a) = teacher\n"
            "  * la biblioteca = library | enseñar = to teach | aprender = to learn"
        ),
        questions=[
            Question("Spanish noun for 'homework':", ["la tarea", "tarea"], "Starts with 'la tar-'."),
            Question("Spanish noun for 'notebook':", ["el cuaderno", "cuaderno"], "Starts with 'el cuad-'."),
            Question("Spanish noun for 'library':", ["la biblioteca", "biblioteca"], "Starts with 'la bibl-'."),
            Question("Spanish noun for 'backpack':", ["la mochila", "mochila"], "Starts with 'la moch-'."),
            Question("Spanish verb for 'to teach':", ["ensenar", "enseñar"], "Starts with 'ens-'."),
            Question("Spanish noun for 'pencil':", ["el lapiz", "el lápiz", "lapiz", "lápiz"], "Starts with 'el láp-'."),
            Question("Spanish noun for 'grade / score' in a class:", ["la nota", "la calificacion", "la calificación", "nota", "calificacion", "calificación"], "la nota or la calificación."),
            Question("Spanish verb for 'to learn':", ["aprender"], "Regular -er verb."),
        ],
    ),
    Topic(
        section="words",
        title="3. Personality & Health",
        learn_text=(
            "VOCABULARY — Personality, Emotions & Health (Repaso C)\n"
            "  * alegre / contento(a) = happy | triste = sad | cansado(a) = tired\n"
            "  * terco(a) = stubborn | perezoso(a) = lazy | simpático(a) = nice\n"
            "  * enfermo(a) = sick | la fiebre = fever | el resfriado = cold\n"
            "  * el médico / el doctor = doctor | la receta = prescription\n"
            "  * la farmacia = pharmacy | sentirse bien/mal = to feel well/bad"
        ),
        questions=[
            Question("Spanish noun for 'fever':", ["la fiebre", "fiebre"], "Starts with 'la fiebr-'."),
            Question("Spanish adjective for 'lazy':", ["perezoso", "perezosa", "perezoso/a"], "Starts with 'perez-'."),
            Question("Spanish noun for 'prescription':", ["la receta", "receta"], "Starts with 'la rec-'."),
            Question("Spanish adjective for 'stubborn':", ["terco", "terca", "terco/a"], "Five letters starting with t-."),
            Question("Spanish noun for 'a cold' (illness):", ["el resfriado", "resfriado"], "Starts with 'el resfr-'."),
            Question("Spanish noun for 'pharmacy':", ["la farmacia", "farmacia"], "Starts with 'la farm-'."),
            Question("Spanish adjective for 'tired':", ["cansado", "cansada", "cansado/a"], "Starts with 'cans-'."),
            Question("Spanish adjective for 'cheerful / happy':", ["alegre", "contento", "contenta"], "alegre or contento/a."),
        ],
    ),
    Topic(
        section="words",
        title="4. Sports",
        learn_text=(
            "VOCABULARY — Sports (Los deportes — Repaso D)\n"
            "  * el fútbol = soccer | el béisbol = baseball | el básquetbol = basketball\n"
            "  * el tenis = tennis | el patinaje sobre el hielo = ice skating\n"
            "  * el equipo = team | el/la jugador(a) = player | el portero = goalie\n"
            "  * la cancha = court | el campo = field | el partido = game/match\n"
            "  * ganar = to win | perder = to lose | empatar = to tie\n"
            "  * bloquear = to block | anotar / encestar = to score / make a basket"
        ),
        questions=[
            Question("Spanish noun for 'goalie / goalkeeper':", ["el portero", "portero"], "From puerta."),
            Question("Spanish verb for 'to tie (a score)':", ["empatar"], "Starts with 'emp-'."),
            Question("Spanish noun for 'basketball court':", ["la cancha", "cancha"], "Starts with 'la canch-'."),
            Question("Spanish noun for 'team':", ["el equipo", "equipo"], "Starts with 'el eq-'."),
            Question("Spanish verb for 'to score / make a basket':", ["anotar", "encestar"], "anotar or encestar."),
            Question("Spanish noun for 'game / match':", ["el partido", "partido"], "Starts with 'el part-'."),
            Question("Spanish verb for 'to win':", ["ganar"], "Opposite of perder."),
            Question("Spanish noun for 'ice skating':", ["el patinaje sobre el hielo", "patinaje sobre el hielo"], "patinaje + sobre el hielo."),
        ],
    ),
    Topic(
        section="words",
        title="5. Shopping & Clothing",
        learn_text=(
            "VOCABULARY — Shopping & Clothing (De compras y la ropa — Repaso E)\n"
            "  * la blusa = blouse | la camisa = shirt | la chaqueta = jacket\n"
            "  * la falda = skirt | los pantalones = pants | los zapatos = shoes\n"
            "  * la talla = clothing size | el número = shoe size\n"
            "  * barato(a) = cheap/inexpensive | caro(a) = expensive\n"
            "  * la liquidación = clearance sale | pagar = to pay | gastar = to spend"
        ),
        questions=[
            Question("Spanish noun for 'clearance sale':", ["la liquidacion", "la liquidación", "liquidacion", "liquidación"], "Starts with 'la liquid-'."),
            Question("Spanish noun for 'clothing size':", ["la talla", "talla"], "Not 'el número'."),
            Question("Spanish adjective for 'inexpensive / cheap':", ["barato", "barata", "barato/a"], "Opposite of caro."),
            Question("Spanish noun for 'skirt':", ["la falda", "falda"], "Starts with 'la fald-'."),
            Question("Spanish noun for 'jacket':", ["la chaqueta", "chaqueta"], "Starts with 'la chaq-'."),
            Question("Spanish verb for 'to spend (money)':", ["gastar"], "Starts with 'gast-'."),
            Question("Spanish noun for 'shoe size':", ["el numero", "el número", "numero", "número"], "Used for shoes, not shirts."),
            Question("Spanish adjective for 'expensive':", ["caro", "cara", "caro/a"], "Opposite of barato."),
        ],
    ),
    Topic(
        section="words",
        title="6. Food & Markets",
        learn_text=(
            "VOCABULARY — Food & Markets (La comida y el mercado)\n"
            "  * el mercado = market | el supermercado = supermarket\n"
            "  * el desayuno = breakfast | el almuerzo = lunch | la cena = dinner\n"
            "  * las frutas = fruits | las verduras / los vegetales = vegetables\n"
            "  * el pollo = chicken | la carne = meat | el pescado = fish\n"
            "  * el pan = bread | el arroz = rice | los frijoles = beans\n"
            "  * la cuenta = bill/check | el/la mesero(a) = waiter/waitress"
        ),
        questions=[
            Question("Spanish noun for 'lunch':", ["el almuerzo", "almuerzo"], "Starts with 'el alm-'."),
            Question("Spanish noun for 'check / bill' at a restaurant:", ["la cuenta", "cuenta"], "Starts with 'la cuent-'."),
            Question("Spanish noun for 'fish' (as food):", ["el pescado", "pescado"], "Not 'el pez'."),
            Question("Spanish noun for 'breakfast':", ["el desayuno", "desayuno"], "Starts with 'el des-'."),
            Question("Spanish noun for 'dinner':", ["la cena", "cena"], "Starts with 'la cen-'."),
            Question("Spanish noun for 'waiter':", ["el mesero", "mesero", "el camarero", "camarero"], "el mesero or el camarero."),
            Question("Spanish noun for 'rice':", ["el arroz", "arroz"], "Ends in -z."),
            Question("Spanish noun for 'vegetables':", ["las verduras", "los vegetales", "verduras", "vegetales"], "las verduras or los vegetales."),
        ],
    ),
    Topic(
        section="words",
        title="7. Airport & Air Travel (Ch. 1)",
        learn_text=(
            "CHAPTER 1 VOCABULARY — En avión (pp. 4-11)\n"
            "  * el equipaje = luggage | la maleta = suitcase | el equipaje de mano = carry-on\n"
            "  * facturar el equipaje = to check luggage | el mostrador = check-in counter\n"
            "  * la tarjeta de embarque = boarding pass | el pasaporte = passport\n"
            "  * el control de seguridad = security checkpoint | la puerta de salida = gate\n"
            "  * el cinturón de seguridad = seatbelt | el compartimiento superior = overhead bin\n"
            "  * despegar = to take off | aterrizar = to land | la pista = runway\n"
            "  * el retraso / la demora = delay | a tiempo = on time"
        ),
        questions=[
            Question("Spanish noun for 'boarding pass':", ["la tarjeta de embarque", "tarjeta de embarque"], "tarjeta + de embarque."),
            Question("Spanish verb for 'to check luggage':", ["facturar"], "Starts with 'fac-'."),
            Question("Spanish noun for 'runway':", ["la pista", "pista"], "Starts with 'la pist-'."),
            Question("Spanish noun for 'overhead bin':", ["el compartimiento superior", "compartimiento superior"], "compartimiento + superior."),
            Question("Spanish verb for 'to take off' (plane):", ["despegar"], "Opposite of aterrizar."),
            Question("Spanish verb for 'to land' (plane):", ["aterrizar"], "Opposite of despegar."),
            Question("Spanish noun for 'seatbelt':", ["el cinturon de seguridad", "el cinturón de seguridad", "cinturon de seguridad", "cinturón de seguridad"], "cinturón + de seguridad."),
            Question("Spanish noun for 'check-in counter':", ["el mostrador", "mostrador"], "Starts with 'el mostr-'."),
        ],
    ),
    Topic(
        section="words",
        title="8. Daily Routine (Ch. 2)",
        learn_text=(
            "CHAPTER 2 VOCABULARY — La rutina diaria (pp. 38-45)\n"
            "  * despertarse = to wake up | levantarse = to get up | estirarse = to stretch\n"
            "  * tomar una ducha = to take a shower | lavarse la cara/el pelo = to wash face/hair\n"
            "  * cepillarse los dientes = to brush teeth | peinarse = to comb hair\n"
            "  * acostarse = to go to bed | dormirse = to fall asleep\n"
            "  * el espejo = mirror | el peine = comb | el cepillo = brush\n"
            "  * el jabón = soap | el champú = shampoo | la pasta dentífrica = toothpaste"
        ),
        questions=[
            Question("Spanish noun for 'mirror':", ["el espejo", "espejo"], "Starts with 'el esp-'."),
            Question("Spanish verb for 'to fall asleep' (reflexive):", ["dormirse"], "dormir + se."),
            Question("Spanish noun for 'comb':", ["el peine", "peine"], "Related to peinarse."),
            Question("Spanish verb for 'to wake up':", ["despertarse"], "Starts with 'desp-'."),
            Question("Spanish verb for 'to stretch':", ["estirarse"], "Starts with 'estir-'."),
            Question("Spanish noun for 'soap':", ["el jabon", "el jabón", "jabon", "jabón"], "Starts with 'el jab-'."),
            Question("Spanish verb for 'to go to bed':", ["acostarse"], "Starts with 'acost-'."),
            Question("Spanish noun for 'toothbrush':", ["el cepillo de dientes", "cepillo de dientes"], "cepillo + de dientes."),
        ],
    ),
    Topic(
        section="words",
        title="9. Body Parts (Ch. 2)",
        learn_text=(
            "CHAPTER 2 VOCABULARY — Las partes del cuerpo (pp. 38-45)\n"
            "  * la cabeza = head | la espalda = back | el estómago = stomach\n"
            "  * el brazo = arm | el codo = elbow | la mano = hand | el dedo = finger/toe\n"
            "  * la pierna = leg | la rodilla = knee | el pie = foot"
        ),
        questions=[
            Question("Spanish noun for 'elbow':", ["el codo", "codo"], "Starts with 'el cod-'."),
            Question("Spanish noun for 'knee':", ["la rodilla", "rodilla"], "Starts with 'la rod-'."),
            Question("Spanish noun for 'back' (body part):", ["la espalda", "espalda"], "Starts with 'la esp-'."),
            Question("Spanish noun for 'head':", ["la cabeza", "cabeza"], "Starts with 'la cab-'."),
            Question("Spanish noun for 'arm':", ["el brazo", "brazo"], "Starts with 'el braz-'."),
            Question("Spanish noun for 'leg':", ["la pierna", "pierna"], "Starts with 'la piern-'."),
            Question("Spanish noun for 'foot':", ["el pie", "pie"], "Three letters."),
            Question("Spanish noun for 'finger / toe':", ["el dedo", "dedo"], "Starts with 'el ded-'."),
        ],
    ),
    Topic(
        section="words",
        title="10. Camping & Backpacking (Ch. 2)",
        learn_text=(
            "CHAPTER 2 VOCABULARY — El camping (pp. 38-45)\n"
            "  * la carpa / la tienda de campaña = tent\n"
            "  * el saco de dormir / la bolsa de dormir = sleeping bag\n"
            "  * armar / montar una carpa = to pitch/set up a tent\n"
            "  * dar una caminata = to take a hike | el/la mochilero(a) = backpacker\n"
            "  * ir de camping = to go camping | divertirse = to have fun"
        ),
        questions=[
            Question("Spanish noun for 'tent':", ["la carpa", "la tienda de campaña", "carpa", "tienda de campaña"], "la carpa or la tienda de campaña."),
            Question("Spanish noun for 'sleeping bag':", ["el saco de dormir", "la bolsa de dormir", "saco de dormir", "bolsa de dormir"], "saco/bolsa + de dormir."),
            Question("Spanish verb phrase for 'to take a hike':", ["dar una caminata"], "dar + una caminata."),
            Question("Spanish noun for 'backpacker':", ["el mochilero", "la mochilera", "mochilero", "mochilera"], "From mochila."),
            Question("Spanish verb for 'to pitch / set up (a tent)':", ["armar", "montar"], "armar or montar."),
            Question("Spanish phrase for 'to go camping':", ["ir de camping", "acampar"], "ir de camping or acampar."),
            Question("Spanish reflexive verb for 'to have fun':", ["divertirse", "pasarlo bien"], "Starts with 'div-'."),
            Question("Spanish noun for 'trail / path' in nature:", ["la senda", "el sendero", "senda", "sendero"], "Starts with 'send-'."),
        ],
    ),
    Topic(
        section="words",
        title="11. Train Travel (Ch. 3)",
        learn_text=(
            "CHAPTER 3 VOCABULARY — En tren (pp. 72-79, 88-93)\n"
            "  * la sala de espera = waiting room | el horario = schedule\n"
            "  * el billete / el boleto = ticket | la tarifa = fare\n"
            "  * el billete sencillo = one-way ticket | de ida y vuelta = round-trip\n"
            "  * la ventanilla / la boletería = ticket window | el quiosco = newsstand\n"
            "  * el andén = platform | la vía = track | el vagón = train car\n"
            "  * el revisor / el cobrador = conductor | el coche comedor = dining car\n"
            "  * subir al tren = to board train | bajar(se) del tren = to get off train\n"
            "  * transbordar = to transfer/change trains | el risco = cliff | el cañón = canyon"
        ),
        questions=[
            Question("Spanish noun for 'platform' at a train station:", ["el anden", "el andén", "anden", "andén"], "Starts with 'el and-'."),
            Question("Spanish noun for 'ticket window':", ["la ventanilla", "la boleteria", "la boletería", "ventanilla", "boleteria", "boletería"], "ventanilla or boletería."),
            Question("Spanish verb for 'to transfer / change trains':", ["transbordar", "cambiar de tren"], "Starts with 'transb-'."),
            Question("Spanish noun for 'dining car':", ["el coche comedor", "coche comedor"], "coche + comedor."),
            Question("Spanish noun for 'train track':", ["la via", "la vía", "via", "vía"], "Three letters with accent."),
            Question("Spanish noun for 'conductor / ticket inspector':", ["el revisor", "el cobrador", "revisor", "cobrador"], "el revisor or el cobrador."),
            Question("Spanish phrase for 'one-way ticket':", ["el billete sencillo", "billete sencillo", "el boleto sencillo", "boleto sencillo"], "billete/boleto + sencillo."),
            Question("Spanish noun for 'timetable / schedule':", ["el horario", "horario"], "Starts with 'el hor-'."),
        ],
    ),
    Topic(
        section="words",
        title="12. Vacations",
        learn_text=(
            "VOCABULARY — Vacations (Las vacaciones — Repaso F)\n"
            "  * las vacaciones = vacation | viajar = to travel | el turista = tourist\n"
            "  * la playa = beach | nadar en el mar = to swim in the ocean\n"
            "  * tomar el sol = to sunbathe | el bronceado = suntan\n"
            "  * la estación de esquí = ski resort | esquiar = to ski\n"
            "  * la telesilla = chairlift | sacar fotos = to take photos\n"
            "  * el hotel = hotel | alojarse = to stay (lodging)"
        ),
        questions=[
            Question("Spanish noun for 'chairlift':", ["la telesilla", "telesilla"], "tele + silla."),
            Question("Spanish phrase for 'to sunbathe':", ["tomar el sol"], "tomar + el sol."),
            Question("Spanish noun for 'ski resort':", ["la estacion de esqui", "la estación de esquí", "estacion de esqui", "estación de esquí"], "estación + de esquí."),
            Question("Spanish noun for 'suntan':", ["el bronceado", "bronceado"], "Starts with 'el bronc-'."),
            Question("Spanish phrase for 'to take photos':", ["sacar fotos", "tomar fotos"], "sacar/tomar + fotos."),
            Question("Spanish noun for 'beach':", ["la playa", "playa"], "Starts with 'la play-'."),
            Question("Spanish verb for 'to ski':", ["esquiar"], "Starts with 'esq-'."),
            Question("Spanish reflexive verb for 'to stay (at a hotel/lodging)':", ["alojarse"], "Starts with 'aloj-'."),
        ],
    ),
    Topic(
        section="words",
        title="13. Numbers, Days & Months",
        learn_text=(
            "NUMBERS, DAYS & MONTHS\n"
            "  * Days: lunes, martes, miércoles, jueves, viernes, sábado, domingo\n"
            "  * Months: enero, febrero, marzo, abril, mayo, junio, julio, agosto,\n"
            "    septiembre, octubre, noviembre, diciembre\n"
            "  * Numbers: veinte (20), treinta (30), cuarenta (40), cincuenta (50),\n"
            "    sesenta (60), setenta (70), ochenta (80), noventa (90), cien (100),\n"
            "    doscientos (200), quinientos (500), mil (1,000)"
        ),
        questions=[
            Question("Month right after 'octubre':", ["noviembre"], "November."),
            Question("Day right before 'viernes':", ["jueves"], "Thursday."),
            Question("Write '80' in Spanish:", ["ochenta"], "Starts with och-."),
            Question("Write '500' in Spanish:", ["quinientos"], "Irregular hundred starting with quin-."),
            Question("Day right after 'martes':", ["miercoles", "miércoles"], "Wednesday."),
            Question("Month right before 'febrero':", ["enero"], "January."),
            Question("Write '60' in Spanish:", ["sesenta"], "Starts with ses- (not set-)."),
            Question("Write '1,000' in Spanish:", ["mil"], "Three letters."),
        ],
    ),
]


class TopicStat:
    def __init__(
        self,
        topic: Topic,
        right: int = 0,
        wrong: int = 0,
        missed_prompts: Optional[List[str]] = None,
    ):
        if not isinstance(topic, Topic):
            raise TypeError("TopicStat requires a valid Topic instance.")
        self.topic = topic
        self.right = max(0, int(right))
        self.wrong = max(0, int(wrong))
        valid_prompts = {q.prompt for q in topic.questions}
        self.missed_prompts: Set[str] = {
            p for p in (missed_prompts or []) if isinstance(p, str) and p in valid_prompts
        }

    @property
    def attempts(self) -> int:
        return self.right + self.wrong

    @property
    def accuracy(self) -> Optional[float]:
        if self.attempts == 0:
            return None
        return (self.right / self.attempts) * 100.0


def load_progress(topics: List[Topic], filepath: str = PROGRESS_FILE) -> List[TopicStat]:
    stats = [TopicStat(t) for t in topics if isinstance(t, Topic)]
    if not os.path.exists(filepath):
        return stats
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return stats
        for s in stats:
            record = data.get(s.topic.title)
            if isinstance(record, dict):
                s.right = max(0, int(record.get("right", 0)))
                s.wrong = max(0, int(record.get("wrong", 0)))
                raw_missed = record.get("missed_prompts", [])
                valid_prompts = {q.prompt for q in s.topic.questions}
                if isinstance(raw_missed, list):
                    s.missed_prompts = {
                        p for p in raw_missed if isinstance(p, str) and p in valid_prompts
                    }
    except Exception as exc:
        print(f"Note: Could not load saved progress ({exc}). Starting fresh.")
    return stats


def save_progress(stats: List[TopicStat], filepath: str = PROGRESS_FILE) -> None:
    try:
        payload = {
            s.topic.title: {
                "section": s.topic.section,
                "right": s.right,
                "wrong": s.wrong,
                "accuracy": round(s.accuracy, 1) if s.accuracy is not None else None,
                "missed_prompts": sorted(s.missed_prompts),
            }
            for s in stats
            if isinstance(s, TopicStat)
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
    except Exception as exc:
        print(f"Note: Could not save progress ({exc}).")


def reset_progress(stats: List[TopicStat], filepath: str = PROGRESS_FILE) -> None:
    for s in stats:
        s.right = 0
        s.wrong = 0
        s.missed_prompts.clear()
    save_progress(stats, filepath)
    print("All topic progress, missed items, and saved scores have been reset.")


def safe_input(prompt: str) -> str:
    try:
        raw = input(prompt)
    except EOFError:
        print("\nEnd of input reached. Wrapping up...")
        return "quit"
    except KeyboardInterrupt:
        print("\nInterrupted by user. Wrapping up...")
        return "quit"
    except Exception as exc:
        print(f"\nInput error ({type(exc).__name__}: {exc}). Please try again.")
        return ""
    return "" if raw is None else str(raw)


def strip_accents(text: str) -> str:
    try:
        return "".join(
            ch for ch in unicodedata.normalize("NFD", str(text)) if unicodedata.category(ch) != "Mn"
        )
    except Exception:
        return ""


def normalize(text: str) -> str:
    try:
        if text is None:
            return ""
        cleaned = " ".join(str(text).strip().lower().rstrip(".!?").split())
        return strip_accents(cleaned)
    except Exception:
        return ""


def _clean_display_title(title: str) -> str:
    return re.sub(r"^\s*\d+\.\s*", "", title.strip())


def _question_lookup() -> Dict[str, Question]:
    lookup: Dict[str, Question] = {}
    for t in TOPICS:
        for q in t.questions:
            lookup[q.prompt] = q
    return lookup


def _question_section_lookup() -> Dict[str, str]:
    section_map: Dict[str, str] = {}
    for t in TOPICS:
        for q in t.questions:
            section_map[q.prompt] = t.section
    return section_map


def collect_missed_questions(
    stats: List[TopicStat],
    section: Optional[str] = None,
) -> List[Question]:
    q_map = _question_lookup()
    sec_map = _question_section_lookup()
    missed: List[Question] = []
    seen_prompts: Set[str] = set()

    for s in stats:
        for prompt in sorted(s.missed_prompts):
            if prompt in seen_prompts or prompt not in q_map:
                continue
            if section in ("grammar", "words") and sec_map.get(prompt) != section:
                continue
            missed.append(q_map[prompt])
            seen_prompts.add(prompt)
    return missed


def find_stat(stats: List[TopicStat], topic: Topic) -> TopicStat:
    for s in stats:
        if s.topic is topic or s.topic.title == topic.title:
            return s
    new_stat = TopicStat(topic)
    stats.append(new_stat)
    return new_stat


def format_topic_progress(stat: TopicStat) -> str:
    if stat.accuracy is None:
        return "[New]"
    return f"[{stat.right}/{stat.attempts} - {stat.accuracy:.0f}%]"


def choose_main_action(missed_count: int = 0) -> str:
    retry_label = f"Retry Missed ({missed_count})" if missed_count > 0 else "Retry Missed (0)"
    while True:
        try:
            print("\n" + "-" * 64)
            print("SPANISH 2 STUDY  (0 to quit & save)")
            print("-" * 64)
            print("  1. Grammar Topics")
            print("  2. Vocabulary Topics")
            print("  3. Mixed Review")
            print("  4. Final Exam")
            print("  5. Progress Report")
            print("  6. Reset Progress")
            print(f"  7. {retry_label}")
            print("  8. Export Report (.txt)")
            print("  0. Quit & Save")
            print("-" * 64)

            choice = normalize(safe_input("Option (0-8): "))
            if not choice:
                raise InvalidInputError("Blank input.")
            if choice in ("0", "quit", "exit", "q"):
                return "quit"
            if choice in ("1", "grammar", "g"):
                return "grammar"
            if choice in ("2", "words", "vocab", "vocabulary", "w"):
                return "words"
            if choice in ("3", "mixed", "review", "m"):
                return "mixed"
            if choice in ("4", "exam", "final", "final exam", "e"):
                return "exam"
            if choice in ("5", "progress", "stats", "report", "p"):
                return "report"
            if choice in ("6", "reset"):
                return "reset"
            if choice in ("7", "retry", "missed", "r"):
                return "retry"
            if choice in ("8", "export", "save report", "txt"):
                return "export"
            raise InvalidInputError("Unrecognized option.")
        except InvalidInputError:
            print("Enter a number from 0 to 8.")


def choose_topic(section: str, stats: List[TopicStat]) -> Optional[Topic]:
    section_topics = [t for t in TOPICS if t.section == section]
    if not section_topics:
        print(f"\nNo topics found for '{section}'.")
        return None

    section_label = "GRAMMAR TOPICS" if section == "grammar" else "VOCABULARY TOPICS"
    cleaned_titles = [_clean_display_title(t.title) for t in section_topics]
    col_width = min(max((len(name) for name in cleaned_titles), default=24) + 2, 42)

    while True:
        try:
            print("\n" + "-" * 64)
            print(f"{section_label}  (type 'back' for main menu)")
            print("-" * 64)
            for idx, (topic, clean_name) in enumerate(zip(section_topics, cleaned_titles), start=1):
                stat = find_stat(stats, topic)
                prog = format_topic_progress(stat)
                print(f"  {idx:2d}. {clean_name:<{col_width}} {prog}")
            print("-" * 64)

            raw = safe_input("Topic # or 'back': ").strip()
            norm_raw = normalize(raw)
            if not norm_raw:
                raise InvalidInputError("Empty input.")
            if norm_raw in ("back", "b", "menu", "quit", "q"):
                return None
            if raw.isdigit():
                num = int(raw)
                if 1 <= num <= len(section_topics):
                    return section_topics[num - 1]
                raise IndexError("Out of range.")

            matches = [
                t
                for t, clean_name in zip(section_topics, cleaned_titles)
                if norm_raw in normalize(clean_name)
            ]
            if len(matches) == 1:
                return matches[0]
            if len(matches) > 1:
                print("Multiple topics match that word—enter the topic number instead.")
                continue
            raise InvalidInputError("Invalid match.")
        except (ValueError, IndexError, InvalidInputError):
            print(f"Enter a number from 1 to {len(section_topics)}, a topic keyword, or 'back'.")


def choose_mode(topic: Topic, prog_label: str = "") -> str:
    display_title = _clean_display_title(topic.title)
    suffix = f"  {prog_label}" if prog_label else ""
    while True:
        try:
            print("\n" + "-" * 64)
            print(f"{display_title}{suffix}")
            print("-" * 64)
            mode = normalize(safe_input("Action (learn / quiz / back): "))
            if not mode:
                raise InvalidInputError("Blank.")
            if mode in ("learn", "l", "aprender"):
                return "learn"
            if mode in ("quiz", "q", "examinar"):
                return "quiz"
            if mode in ("back", "b", "menu"):
                return "back"
            raise InvalidInputError("Invalid mode.")
        except InvalidInputError:
            print("Type 'learn', 'quiz', or 'back'.")


def run_learn(topic: Topic) -> None:
    print("\n" + "=" * 64)
    print(f"LEARN: {_clean_display_title(topic.title)}")
    print("=" * 64)
    print(topic.learn_text if topic.learn_text else "No study notes available for this topic.")


def ask_question_list(
    questions: List[Question],
    stats: List[TopicStat],
    header_title: str,
    allow_hints: bool = True,
    clear_missed_on_correct: bool = True,
) -> Tuple[int, int]:
    if not questions:
        print("\nNo questions available.")
        return 0, 0

    pool = questions[:]
    random.shuffle(pool)

    cmd_hint = (
        "Commands: 'hint' for clue | 'quit' to exit & save"
        if allow_hints
        else "Exam mode (hints off) | Type 'quit' to exit & save"
    )
    print("\n" + "=" * 64)
    print(f"{header_title}  ({len(pool)} questions)")
    print(cmd_hint)
    print("=" * 64)

    session_right = 0
    session_wrong = 0

    for i, item in enumerate(pool, start=1):
        clean_topic = _clean_display_title(item.topic_title)
        while True:
            print(f"\n[{i}/{len(pool)}] {clean_topic}")
            print(item.prompt)
            user_ans = safe_input("> ")
            norm_ans = normalize(user_ans)
            if norm_ans == "quit":
                print("Saved progress and exited early.")
                save_progress(stats)
                return session_right, session_wrong
            if norm_ans == "hint":
                if allow_hints:
                    print(f"  Hint: {item.hint or 'No hint available.'}")
                else:
                    print("  Hints are disabled in Final Exam mode.")
                continue
            if not norm_ans:
                print("  Enter an answer, 'hint', or 'quit'.")
                continue
            break

        accepted = {normalize(a) for a in item.answers if a is not None}
        accepted.discard("")

        matched_topic = next((t for t in TOPICS if t.title == item.topic_title), None)
        stat = find_stat(stats, matched_topic) if matched_topic else None

        if norm_ans in accepted:
            print("  Correct.")
            session_right += 1
            if stat:
                stat.right += 1
                if clear_missed_on_correct:
                    stat.missed_prompts.discard(item.prompt)
        else:
            sample_ans = ", ".join(item.answers)
            print(f"  Incorrect — Accepted: {sample_ans}")
            session_wrong += 1
            if stat:
                stat.wrong += 1
                stat.missed_prompts.add(item.prompt)

    save_progress(stats)
    return session_right, session_wrong


def run_quiz(topic: Topic, stats: List[TopicStat]) -> None:
    right, wrong = ask_question_list(
        topic.questions,
        stats,
        header_title=f"QUIZ: {_clean_display_title(topic.title)}",
        allow_hints=True,
    )
    total = right + wrong
    if total > 0:
        pct = (right / total) * 100
        print(f"\nQuiz Complete — '{_clean_display_title(topic.title)}': {right}/{total} ({pct:.0f}%)")


def run_retry_missed(stats: List[TopicStat]) -> None:
    all_missed = collect_missed_questions(stats)
    if not all_missed:
        print("\nNo missed questions to retry right now.")
        return

    grammar_missed = collect_missed_questions(stats, section="grammar")
    words_missed = collect_missed_questions(stats, section="words")

    selected_section: Optional[str] = None
    selected_pool = all_missed
    header = "RETRY MISSED QUESTIONS (ALL)"

    if grammar_missed and words_missed:
        print("\n" + "-" * 64)
        print("RETRY MISSED — CHOOSE SCOPE")
        print("-" * 64)
        print(f"  1. All Missed ({len(all_missed)})")
        print(f"  2. Grammar Only ({len(grammar_missed)})")
        print(f"  3. Vocabulary Only ({len(words_missed)})")
        print("-" * 64)

        while True:
            choice = normalize(safe_input("Scope (1-3 or 'back'): "))
            if choice in ("back", "b", "quit", "q"):
                return
            if choice in ("1", "all", "a"):
                selected_section = None
                selected_pool = all_missed
                header = "RETRY MISSED QUESTIONS (ALL)"
                break
            if choice in ("2", "grammar", "g"):
                selected_section = "grammar"
                selected_pool = grammar_missed
                header = "RETRY MISSED QUESTIONS (GRAMMAR)"
                break
            if choice in ("3", "words", "vocab", "vocabulary", "w"):
                selected_section = "words"
                selected_pool = words_missed
                header = "RETRY MISSED QUESTIONS (VOCABULARY)"
                break
            print("Enter 1, 2, 3, or 'back'.")
    elif grammar_missed:
        selected_section = "grammar"
        selected_pool = grammar_missed
        header = "RETRY MISSED QUESTIONS (GRAMMAR)"
    else:
        selected_section = "words"
        selected_pool = words_missed
        header = "RETRY MISSED QUESTIONS (VOCABULARY)"

    right, wrong = ask_question_list(
        selected_pool,
        stats,
        header_title=header,
        allow_hints=True,
        clear_missed_on_correct=True,
    )
    remaining_scope = len(collect_missed_questions(stats, section=selected_section))
    remaining_total = len(collect_missed_questions(stats))
    total = right + wrong
    if total > 0:
        pct = (right / total) * 100
        print(
            f"\nRetry Score: {right}/{total} ({pct:.0f}%)  |  "
            f"Remaining in scope: {remaining_scope}  |  Total missed: {remaining_total}"
        )


def run_mixed_review(stats: List[TopicStat]) -> None:
    print("\n" + "-" * 64)
    print("MIXED REVIEW MODE")
    print("-" * 64)
    print("  1. Weakest Topics (<80% or unpracticed)")
    print("  2. Grammar Only")
    print("  3. Vocabulary Only")
    print("  4. All Topics")
    print("-" * 64)

    while True:
        choice = normalize(safe_input("Scope (1-4 or 'back'): "))
        if choice in ("back", "b", "quit", "q"):
            return
        if choice in ("1", "2", "3", "4"):
            break
        print("Enter 1, 2, 3, 4, or 'back'.")

    if choice == "1":
        target_topics = [s.topic for s in stats if s.accuracy is None or s.accuracy < 80.0]
        if not target_topics:
            print("All topics are at 80%+—pulling from all topics instead.")
            target_topics = TOPICS[:]
        label = "MIXED REVIEW: Weak & Unpracticed"
    elif choice == "2":
        target_topics = [t for t in TOPICS if t.section == "grammar"]
        label = "MIXED REVIEW: Grammar"
    elif choice == "3":
        target_topics = [t for t in TOPICS if t.section == "words"]
        label = "MIXED REVIEW: Vocabulary"
    else:
        target_topics = TOPICS[:]
        label = "MIXED REVIEW: All Topics"

    all_q = [q for t in target_topics for q in t.questions]
    random.shuffle(all_q)

    while True:
        raw_count = normalize(safe_input(f"Questions (1-{len(all_q)}, default 15): "))
        if not raw_count:
            count = min(15, len(all_q))
            break
        if raw_count.isdigit() and 1 <= int(raw_count) <= len(all_q):
            count = int(raw_count)
            break
        print(f"Enter a number between 1 and {len(all_q)}.")

    right, wrong = ask_question_list(all_q[:count], stats, header_title=label, allow_hints=True)
    total = right + wrong
    if total > 0:
        pct = (right / total) * 100
        print(f"\nMixed Review Score: {right}/{total} ({pct:.0f}%)")


def run_final_exam(stats: List[TopicStat]) -> None:
    print("\n" + "-" * 64)
    print("FINAL EXAM MODE")
    print("-" * 64)
    print(f"1 random question per topic ({len(TOPICS)} questions total, hints off).")
    confirm = normalize(safe_input("Start Final Exam? (yes/no): "))
    if confirm not in ("yes", "y", "si"):
        return

    exam_questions: List[Question] = []
    for t in TOPICS:
        if t.questions:
            exam_questions.append(random.choice(t.questions))

    right, wrong = ask_question_list(
        exam_questions,
        stats,
        header_title="SPANISH 2 FINAL EXAM",
        allow_hints=False,
    )
    total = right + wrong
    if total > 0:
        pct = (right / total) * 100
        if pct >= 90:
            grade = "A (Excellent)"
        elif pct >= 80:
            grade = "B (Strong)"
        elif pct >= 70:
            grade = "C (Passing)"
        else:
            grade = "Needs Review"
        print("\n" + "=" * 64)
        print(f"FINAL EXAM: {right}/{total} ({pct:.1f}%) — Grade: {grade}")
        print("=" * 64)


def build_export_report(stats: List[TopicStat]) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_topics = len(TOPICS)
    total_questions = sum(len(t.questions) for t in TOPICS)

    attempted = [s for s in stats if s.attempts > 0]
    total_right = sum(s.right for s in attempted)
    total_wrong = sum(s.wrong for s in attempted)
    total_q = total_right + total_wrong
    overall_pct = (total_right / total_q) * 100.0 if total_q > 0 else 0.0

    missed_items = collect_missed_questions(stats)

    lines: List[str] = [
        "=" * 68,
        "SPANISH 2 STUDY & QUIZ PROGRESS REPORT",
        "=" * 68,
        f"Generated:        {now_str}",
        f"Curriculum:       {total_topics} Topics | {total_questions} Total Questions",
        f"Topics Practiced: {len(attempted)}/{total_topics}",
        f"Overall Score:    {total_right}/{total_q} ({overall_pct:.1f}%)",
        f"Missed Queued:    {len(missed_items)}",
        "",
        "-" * 68,
        "PER-TOPIC BREAKDOWN",
        "-" * 68,
    ]

    if not attempted:
        lines.append("No quiz questions have been answered yet.")
    else:
        for s in attempted:
            pct = s.accuracy or 0.0
            sec_label = "Grammar" if s.topic.section == "grammar" else "Vocab"
            clean_name = _clean_display_title(s.topic.title)
            missed_cnt = len(s.missed_prompts)
            missed_str = f" | Missed: {missed_cnt}" if missed_cnt > 0 else ""
            lines.append(
                f"  [{sec_label:<7}] {clean_name:<40} "
                f"{s.right}/{s.attempts} ({pct:.0f}%){missed_str}"
            )

    strong = [
        f"{_clean_display_title(s.topic.title)} ({s.accuracy or 0.0:.0f}%)"
        for s in attempted
        if (s.accuracy or 0.0) >= 80.0 and not s.missed_prompts
    ]
    improve = [
        f"{_clean_display_title(s.topic.title)} ({s.accuracy or 0.0:.0f}%)"
        for s in attempted
        if (s.accuracy or 0.0) < 80.0 or s.missed_prompts
    ]

    lines.extend([
        "",
        "-" * 68,
        "STRONG TOPICS (80%+ & 0 MISSED)",
        "-" * 68,
    ])
    lines.extend([f"  + {item}" for item in strong] if strong else ["  - None yet."])

    lines.extend([
        "",
        "-" * 68,
        "TOPICS NEEDING PRACTICE (<80% OR HAS MISSED ITEMS)",
        "-" * 68,
    ])
    lines.extend([f"  - {item}" for item in improve] if improve else ["  - None."])

    lines.extend([
        "",
        "=" * 68,
        f"MISSED QUESTIONS TO RETRY ({len(missed_items)})",
        "=" * 68,
    ])

    if not missed_items:
        lines.append("No missed questions currently queued.")
    else:
        for idx, q in enumerate(missed_items, start=1):
            clean_topic = _clean_display_title(q.topic_title)
            accepted_str = ", ".join(q.answers)
            lines.append(f"\n{idx}. [{clean_topic}]")
            lines.append(f"   Prompt:   {q.prompt}")
            lines.append(f"   Accepted: {accepted_str}")
            if q.hint:
                lines.append(f"   Hint:     {q.hint}")

    lines.append("\n" + "=" * 68 + "\n")
    return "\n".join(lines)


def export_report(stats: List[TopicStat], default_path: str = REPORT_FILE) -> None:
    raw_name = safe_input(f"\nExport filename (Enter for '{default_path}'): ").strip()
    filepath = raw_name if raw_name else default_path
    if not filepath.lower().endswith(".txt"):
        filepath = f"{filepath}.txt"

    try:
        report_text = build_export_report(stats)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_text)
        print(f"Exported report to '{filepath}'.")
    except Exception as exc:
        print(f"Could not export report ({type(exc).__name__}: {exc}).")


def print_summary(stats: List[TopicStat], title: str = "PROGRESS REPORT") -> None:
    print("\n" + "=" * 64)
    print(title)
    print("=" * 64)

    attempted = [s for s in stats if s.attempts > 0]
    if not attempted:
        print("No quiz questions answered yet.")
        return

    total_right = sum(s.right for s in attempted)
    total_wrong = sum(s.wrong for s in attempted)
    total_q = total_right + total_wrong
    overall_pct = (total_right / total_q) * 100 if total_q > 0 else 0.0
    topics_covered = len(attempted)
    total_missed = len(collect_missed_questions(stats))

    print(f"Topics Practiced: {topics_covered}/{len(TOPICS)}")
    print(f"Overall Accuracy: {total_right}/{total_q} ({overall_pct:.1f}%)")
    print(f"Missed Queue:     {total_missed} question(s)\n")

    strong: List[str] = []
    improve: List[str] = []

    for s in attempted:
        pct = s.accuracy or 0.0
        sec_label = "Grammar" if s.topic.section == "grammar" else "Vocab"
        clean_name = _clean_display_title(s.topic.title)
        missed_note = f" [{len(s.missed_prompts)} missed]" if s.missed_prompts else ""
        print(f"  - [{sec_label:<7}] {clean_name:<38} {s.right}/{s.attempts} ({pct:.0f}%){missed_note}")
        if pct >= 80.0 and not s.missed_prompts:
            strong.append(f"{clean_name} ({pct:.0f}%)")
        elif pct < 80.0 or s.missed_prompts:
            improve.append(f"{clean_name} ({pct:.0f}%{missed_note})")

    print("\nStrong Topics (80%+ & 0 missed):")
    if strong:
        for item in strong:
            print(f"  + {item}")
    else:
        print("  - None yet.")

    print("\nNeeds Practice (<80% or has missed items):")
    if improve:
        for item in improve:
            print(f"  - {item}")
    else:
        print("  - None.")


def main() -> None:
    try:
        total_q_count = sum(len(t.questions) for t in TOPICS)
        print("=" * 64)
        print(f"SPANISH 2 STUDY TOOL ({len(TOPICS)} Topics | {total_q_count} Questions)")
        print("=" * 64)
        stats = load_progress(TOPICS)
        practiced_count = sum(1 for s in stats if s.attempts > 0)
        if practiced_count > 0:
            print(f"Loaded '{PROGRESS_FILE}' ({practiced_count}/{len(TOPICS)} topics practiced).")

        while True:
            missed_count = len(collect_missed_questions(stats))
            action = choose_main_action(missed_count)
            if action == "quit":
                break
            elif action in ("grammar", "words"):
                topic = choose_topic(action, stats)
                if topic is None:
                    continue
                stat = find_stat(stats, topic)
                mode = choose_mode(topic, format_topic_progress(stat))
                if mode == "learn":
                    run_learn(topic)
                elif mode == "quiz":
                    run_quiz(topic, stats)
            elif action == "mixed":
                run_mixed_review(stats)
            elif action == "exam":
                run_final_exam(stats)
            elif action == "retry":
                run_retry_missed(stats)
            elif action == "report":
                print_summary(stats)
            elif action == "export":
                export_report(stats)
            elif action == "reset":
                confirm = normalize(safe_input("Erase all saved progress? (yes/no): "))
                if confirm in ("yes", "y"):
                    reset_progress(stats)

        save_progress(stats)
        print_summary(stats, title="SESSION & SAVED PROGRESS SUMMARY")
        print(f"\nSaved to '{PROGRESS_FILE}'. ¡Buena suerte en Español 2!")
    except Exception as exc:
        print(f"\nA fatal error occurred ({type(exc).__name__}: {exc}). Exiting safely.")


if __name__ == "__main__":
    main()


