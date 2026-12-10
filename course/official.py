"""Checks the course against the official syllabus by level: the British Council / EAQUALS Core Inventory for General English
(North, Ortega and Sheehan, 2010), which lists the functions, grammar, discourse markers and topics taught from A1 to C1.
https://www.eaquals.org/resources/the-core-inventory-for-general-english/

Lingovia teaches by speaking, so only what a learner SAYS is looked at (their phrases and their lines in the scenes), and the points
of the inventory that only concern reading or writing are left out. Each point is looked for with a pattern: this finds what is
missing, it does not prove that a point is taught well. The inventory stops at C1; C2 has no official list of content.

Lingovia's A0 and A1 together cover the official A1.

Usage: python3 course/official.py course/fr-en            (prints what is covered and what is missing)
"""
import json, os, re, sys

P = r"(\w+ed|told|made|given|done|seen|taken|built|known|paid|sent|driven|written|shown|held|said|found|left|lost|caught|sold|kept)"
INV = {
 'A1': {'levels': ['A0', 'A1'], 'points': {
  'F: greetings': r"\b(hello|goodbye|good (morning|evening)|nice to meet you|see you)\b",
  'F: giving personal information': r"\b(my name is|i'm from|i live in|i'm \w+ years old|i'm (french|a ))\b",
  'F: directions': r"\b(turn (left|right)|straight ahead|on the (left|right)|where('s| is) the)\b",
  'F: describing habits and routines': r"\b(every day|i get up|i go to (work|bed)|in the (morning|evening))\b",
  'F: telling the time': r"\b(o'clock|half past|quarter (past|to)|what time is it|what's the time)\b",
  'F: understanding and using numbers': r"\b(eleven|twelve|thirteen|fifteen|twenty|thirty|forty|fifty|a hundred)\b",
  'F: understanding and using prices': r"\b(how much (is|are|does)|it('s| is| costs) \w+ (euros?|pounds?))\b",
  'G: to be, questions and negatives': r"\b(are you|is (it|he|she|there)|i'm not|isn't|aren't)\b",
  'G: present continuous': r"\b(i'm|is|are|he's|she's|we're|they're) (not )?\w{3,}ing\b",
  'G: there is / there are': r"\bthere('s| is| are)\b",
  'G: possessives (my, your, his, her, \'s)': r"\b(my|your|his|her|our|their) \w+",
  'G: prepositions of place': r"\b(next to|in front of|behind|under|between|near|opposite)\b",
  'G: prepositions of time (in, on, at)': r"\b(at (seven|eight|nine|ten|noon|night|\w+ o'clock)|on (monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in (the (morning|evening|afternoon)|january|july|summer|winter))\b",
  'G: how much / how many': r"\bhow (much|many)\b",
  "G: I'd like": r"\bi'd like\b",
  'G: imperatives': r"(^|[.!?,] )(turn|go straight|take the|wait|come (in|here|with)|sit down|look|listen|don't (worry|forget))\b",
  "G: can / can't / could": r"\b(can|can't|could|couldn't)\b",
  'G: past simple of "to be" (was, were)': r"\b(was|were|wasn't|weren't)\b",
  'G: past simple (went, did, had...)': r"\b(went|did|didn't|had|saw|bought|ate|played|watched|visited|stayed|worked)\b",
  'G: going to': r"\bgoing to \w+",
  'G: comparatives and superlatives': r"\b(\w+er than|more \w+ than|the (best|worst|most \w+|\w+est))\b",
  'G: adverbs of frequency': r"\b(always|usually|often|sometimes|never)\b",
  'G: like / love / hate + -ing': r"\b(like|love|hate|enjoy) \w+ing\b",
  'G: basic intensifiers (very, really)': r"\b(very|really)\b",
  'D: and, but, because': r"\bbecause\b",
  'T: family life': r"\b(mother|father|brother|sister|family|children|parents)\b",
  'T: hobbies, leisure': r"\b(i play|swimming|(at|on) the weekend|on weekends|in my free time|music|football|soccer)\b",
  'T: holidays': r"\b(on (holiday|vacation)|holidays?|vacation|the beach|hotel)\b",
  'T: shopping': r"\b(i'll take it|i'm looking for|how much is|the shop|a bottle of)\b",
  'T: work and jobs': r"\b(i work|my job|i'm a (teacher|nurse|doctor|student|engineer)|at work|office)\b",
  'T: food and drink': r"\b(coffee|tea|breakfast|lunch|dinner|bread|water|hungry)\b" }},
 'A2': {'levels': ['A2'], 'points': {
  'F: describing past experiences': r"\b(i went|we went|it was|i saw|we stayed|i visited|last (weekend|week|year|night))\b",
  'F: describing people, places and things': r"\b(tall|friendly|beautiful|comfortable|crowded|quiet|noisy|modern|lovely|delicious)\b",
  'F: obligation and necessity': r"\b(have to|has to|had to|don't have to|must|need to)\b",
  'F: requests': r"\b(could (you|i|we)|can (you|i|we)|would you mind)\b",
  'F: suggestions': r"\b(let's|shall we|why don't we|how about|what about)\b",
  'F: invitations': r"\bwould you like to\b",
  'F: apologies': r"\b(i'm (so |really )?sorry|sorry (for|about|i|to))\b",
  'F: feelings': r"\b(i feel|i felt|i'm (happy|tired|worried|excited|bored|nervous|afraid))\b",
  'G: comparative with than': r"\b(\w+er|more \w+|less \w+) than\b",
  'G: superlative (the biggest, the most)': r"\bthe (best|worst|most \w+|\w+est)\b",
  'G: countables, much / many / some / any': r"\b(some|any|much|many|a few|a lot of)\b",
  'G: future with will': r"\b(will|i'll|we'll|it'll|won't)\b",
  'G: going to': r"\bgoing to \w+",
  'G: present continuous for future': r"\b(i'm|we're|are you|they're|he's|she's) (meeting|seeing|leaving|coming|having|flying|working|going) [^.?!]*(tomorrow|tonight|next|on \w+day|at \w+)\b",
  'G: gerunds and like/want/would like + verb': r"\b((like|enjoy|love|hate|mind) \w+ing|want to \w+|would like to \w+|i'd like to \w+)\b",
  'G: have to': r"\b(have to|has to|had to)\b",
  'G: should': r"\bshould(n't)?\b",
  'G: can / could': r"\b(can|could)\b",
  'G: past continuous': r"\b(was|were) \w{3,}ing\b",
  'G: past simple': r"\b(went|did|didn't|had|saw|bought|ate|lost|ordered|stayed|arrived|called)\b",
  'G: common phrasal verbs': r"\b(get up|pick up|turn (on|off)|look for|come back|go out|put on|take off|find out|call (me |you |him |her )?back|hold on|try (it |them )?on|check in)\b",
  'G: present perfect': r"\b(i've|we've|you've|have you|has|haven't|hasn't) (\w+ly |never |ever |just |already )?" + P.replace('(', '(been|gone|had|', 1) + r"\b",
  'G: wh- questions in the past': r"\b(what|where|when|who|how|why) (did|was|were)\b",
  'G: zero and first conditional': r"\bif [^.?!]{2,45}(will|'ll|won't|can|i'm|we're)\b",
  'D: sequencing in the past (first, then, after that)': r"\b(first|then|after that|finally|later)\b",
  'T: education': r"\b(school|university|study|studied|course|class|teacher|exam)\b",
  'T: holidays, travel and services': r"\b(reservation|flight|hotel|airport|check-in|ticket)\b",
  'T: work and jobs': r"\b(i work as|colleagues|meeting|my boss|in charge of)\b",
  'T: shopping': r"\b(size|try (it|them) on|cheaper|the blue one)\b" }},
 'B1': {'levels': ['B1'], 'points': {
  'F: checking understanding': r"\b(do you (see|know) what i mean|does that make sense|you mean|if i understand|so you're saying)\b",
  'F: describing experiences and events': r"\b(it turned out|in the end|suddenly|while i was|the best part)\b",
  'F: describing feelings and emotions': r"\b(i felt|i was (so |really )?(relieved|upset|disappointed|thrilled|annoyed|nervous)|it bothers me|fed up)\b",
  'F: opinions, agreeing and disagreeing': r"\b(i agree|i disagree|i see your point|i'd say|as far as i'm concerned|i'm not sure i agree)\b",
  'F: opening and closing a conversation': r"\b(by the way|anyway|i'd better (go|be going)|it was (nice|good|great) (talking|to see|seeing)|speaking of|how have you been)\b",
  'F: managing the conversation (interrupting, changing topic)': r"\b(sorry to interrupt|can i (just )?(say|add)|going back to|as i was saying|let me finish|where was i|that reminds me)\b",
  'G: intensifiers too / enough': r"\b(too \w+|\w+ enough|enough \w+)\b",
  'G: question tags': r"\b(isn't it|aren't you|don't you|didn't you|wasn't it|won't you|can't you|doesn't it|haven't you|shouldn't we|do you|is it)\?",
  'G: second conditional': r"\bif (i|we|you|he|she|they|it) (had|were|was|could|knew|won|lived|didn't)[^.?!]*\b(would|'d|could|wouldn't)\b",
  'G: third conditional': r"\b(if (i|we|you|he|she|they) had(n't)? [^.?!]*\b(would|could|might)(n't)? have|i wish i had)\b",
  'G: connectors of cause and contrast': r"\b(although|however|because of|so that|even though|as a result|therefore|despite|in spite of|unless)\b",
  'G: future continuous': r"\b(will|'ll|won't) be \w{3,}ing\b",
  "G: must / can't for deduction": r"\b(must be|can't be|must have|can't have)\b",
  'G: might, may, probably': r"\b(might|may|probably)\b",
  'G: should have / might have': r"\b(should|might|could)(n't)? have\b",
  'G: must / have to': r"\b(must|have to|had to)\b",
  'G: past continuous': r"\b(was|were) \w{3,}ing\b",
  'G: past perfect': r"\b(had|hadn't|'d) (never |already |just )?(\w+ed|been|gone|seen|done|left|met|lost|forgotten)\b",
  'G: present perfect continuous': r"\b(have|has|'ve|'s) been \w{3,}ing\b",
  'G: present perfect vs past simple': r"\b(i've|we've|have you|has|haven't) (\w+ly |never |ever |just |already )?(been|\w+ed|seen|done|gone|had|made|worked)\b",
  'G: reported speech': r"\b(said|told (me|us|him|her)|was told|asked (me|if)|mentioned) (that |if |me )?",
  'G: simple passive': r"\b(is|are|was|were) (\w+ly )?" + P + r"\b",
  'G: will / going to for prediction': r"\b(i think|probably|i'm sure|i bet|i doubt)[^.?!]*(will|'ll|going to|won't)\b",
  'G: used to': r"\bused to\b",
  'D: story linkers (as soon as, eventually, meanwhile)': r"\b(first of all|after that|eventually|in the end|meanwhile|suddenly|as soon as|luckily)\b",
  'T: books, film and media': r"\b(the plot|series|film|movie|show|book|podcast|watching|episode)\b",
  'T: education and work': r"\b(interview|career|studies|degree|experience|skills)\b",
  'T: news and current affairs': r"\b(the news|in the news|headline|article|i read that)\b" }},
 'B2': {'levels': ['B2'], 'points': {
  'F: critiquing and reviewing': r"\b(overrated|underrated|well written|well acted|it lacks|the weakest|the strongest|over the top|falls flat|an acquired taste)\b",
  'F: describing hopes and plans': r"\b(i hope to|i'm hoping|i'm planning to|i intend to|my aim is|i'm determined to)\b",
  'F: developing an argument': r"\b(the real issue|it boils down to|on balance|that's a fair argument|the main reason)\b",
  'F: encouraging another speaker to continue': r"\b(go on|tell me more|what do you make of|how do you see|i'd love to hear|what's your take|what about you)\b",
  'F: agreement and disagreement': r"\b(i take your point|i couldn't agree more|i'm not entirely convinced|with all due respect|i beg to differ|i'm with you)\b",
  'F: reaction such as indifference': r"\b(i don't mind|i'm not bothered|it makes no difference|i couldn't care less|fair enough|i'm not fussed|so what|either way)\b",
  'F: reacting with interest, sympathy, surprise': r"(really\?|no way|you're kidding|that's (awful|amazing|a shame)|what a (shame|relief|nightmare)|how (awful|exciting)|i'm sorry to hear|good for you|you won't believe)",
  'F: speculating': r"\b(i suppose|i imagine|it could be that|perhaps|presumably|chances are|i bet|it's bound to|likely to)\b",
  'F: taking the initiative': r"\b(shall we|why don't we|let's (start|move on|get|circle)|i suggest|how about we|i'd like to (flag|bring up|raise))\b",
  'F: summarising and evaluating': r"\b(to sum up|in short|overall|all in all|the bottom line|what it comes down to|to cut a long story short)\b",
  'G: future continuous': r"\b(will|'ll|won't) be \w{3,}ing\b",
  'G: future perfect': r"\b(will|'ll|won't) have \w+",
  'G: mixed conditionals': r"\bif (i|we|you|he|she|they) had(n't)? [^.?!,]*,? (i|we|you|he|she|they|it) (would|'d|wouldn't) (be|still|not be|have to|know)\b",
  "G: modals in the past (can't have, needn't have, should have)": r"\b(can't|needn't|couldn't|must|might|may|should|shouldn't|would|wouldn't) have\b",
  'G: modals of deduction and speculation': r"\b(must|might|may|could|can't) (be|have)\b",
  'G: narrative tenses (past perfect, past continuous)': r"\b(had (never |already |just )?(\w+ed|been|gone|seen|done)|(was|were) \w{3,}ing)\b",
  'G: passives': r"\b(is|are|was|were|been|being|be|get|got) (\w+ly )?" + P + r"\b",
  'G: past perfect continuous': r"\bhad been \w{3,}ing\b",
  'G: relative clauses': r"\b(who|which|whose|whom)\b",
  'G: reported speech': r"\b(said|told (me|us|him|her)|was told|claimed|argued|pointed out|admitted) (that )?",
  'G: wish / if only': r"\b(i wish|if only)\b",
  'G: would for past habits, used to': r"\b(used to|would (always|often|sometimes|spend|sit))\b",
  'D: although, in spite of, despite': r"\b(although|in spite of|despite|even though|whereas)\b",
  'D: markers that structure formal speech': r"\b(firstly|to begin with|on the one hand|on the other hand|in conclusion|moreover|furthermore|what's more)\b",
  'T: arts, books and film': r"\b(film|movie|novel|series|comedy|director|the plot|exhibition)\b",
  'T: news, media and current affairs': r"\b(housing|inflation|the media|social media|climate|wages|the gap between)\b" }},
 'C1': {'levels': ['C1'], 'points': {
  'F: conceding a point': r"\b(granted|admittedly|i'll give you that|fair point|you have a point|i concede|true, but)\b",
  'F: critiquing constructively': r"\b(it would be stronger if|have you considered|one thing i'd (change|question)|falls short|could benefit from|came across as)\b",
  'F: defending a point of view persuasively': r"\b(a compelling case|i stand by|the evidence (shows|suggests)|let me walk you through|make no mistake)\b",
  'F: emphasising a point': r"\b(what (really )?(matters|worries|strikes|concerns)|it('s| is| was) \w+ (that|who)|the (thing|fact|point) is|above all|i can't stress)\b",
  'F: expressing certainty, probability and doubt': r"\b(undoubtedly|there's no doubt|in all likelihood|i very much doubt|bound to|(highly )?(likely|unlikely)|arguably)\b",
  'F: tentative opinions, hedging': r"\b(i'd be inclined|it seems to me|i would argue|i tend to think|it might be worth|if i'm not mistaken|as i understand it|off the top of my head)\b",
  'F: responding to counterarguments': r"\b(that may (well )?be (so|true)|even so|that's beside the point|it doesn't follow|i take your point|with respect|nevertheless)\b",
  'F: speculating about causes and consequences': r"\b(might well have|could have been|had it not been|a knock-on effect|would have led|presumably|a slippery slope)\b",
  'F: summarising and glossing': r"\b(in other words|that is to say|what this (means|boils down to)|to put it (simply|another way|bluntly)|in a nutshell|the takeaway)\b",
  'G: inversion with negative adverbials': r"\b(not only (do|did|is|does|have|has)|rarely (do|have|does)|seldom|never have|little did|no sooner|hardly had|only then|under no circumstances|not until)\b",
  'G: mixed conditionals': r"\b(had (i|we|they|he|she)|if (i|we|you|he|she|they) had(n't)?) [^.?!,]*,? ?(i|we|you|he|she|they|it) (would|'d|wouldn't) (be|still|not be|have)\b",
  'G: modals in the past': r"\b(can't|needn't|couldn't|must|might|may|should|shouldn't|would|wouldn't) have\b",
  'G: all passive forms': r"\b(being|been|to be|having been|is|are|was|were|get|got) (\w+ly )?" + P + r"\b",
  'G: wish / if only for regrets': r"\b(i wish (i|we|they|he|she) had|if only (i|we|they) had)\b",
  'G: narrative tenses': r"\b(had (never |already |just )?(\w+ed|been|gone|seen|done)|(was|were) \w{3,}ing)\b",
  'D: logical markers': r"\b(nevertheless|nonetheless|whereas|insofar|thereby|hence|consequently|by the same token|that said|having said that)\b",
  'D: signposting': r"\b(let me (start|begin|walk you|turn to|move on|put it)|which brings me to|to come back to|bear with me)\b",
  'V: vague language, approximating': r"\b(sort of|kind of|or so|or something|more or less|roughly|give or take|and so on|thereabouts)\b",
  'V: formal and informal registers': r"\b(i regret to inform|should you require|to put it bluntly|bad news, i'm afraid)\b",
  'V: idiomatic expressions': r"\b(a blessing in disguise|read between the lines|in the loop|at a crossroads|common ground|clear the air)\b",
  'T: news and current affairs': r"\b(inflation|policy|the economy|election|across the board)\b",
  'T: scientific developments': r"\b(research|data|scientists?|technology|artificial intelligence|study shows|evidence)\b",
  'T: arts, books and media': r"\b(novel|film|movie|the media|exhibition|the author|review)\b" }},
}
NAME = {'F': 'Fonctions', 'G': 'Structures', 'D': 'Connecteurs', 'V': 'Vocabulaire', 'T': 'Thèmes'}


def said(folder, lv):
    d = json.load(open(os.path.join(folder, lv + '.json'), encoding='utf-8'))
    out = []
    for t in d['themes']:
        for l in t['lessons']:
            out += [x['learner'] for k in ('dialogue', 'dialogue2') for x in l.get(k, [])] + [x['en'] for x in l.get('items', [])]
    return ' . '.join(out).lower().replace('’', "'")


def main(folder):
    total = got = 0
    for off, spec in INV.items():
        text = ' . '.join(said(folder, lv) for lv in spec['levels'])
        miss, thin = [], []
        for name, pat in spec['points'].items():
            n = len(re.findall(pat, text))
            total += 1
            got += n > 0
            if not n:
                miss.append(name)
            elif n < 3:
                thin.append(f'{name} ({n})')
        print(f"\nOfficial {off} (Lingovia {' + '.join(spec['levels'])}): {len(spec['points']) - len(miss)} of {len(spec['points'])} points found")
        if miss:
            print('  MISSING:', ' | '.join(miss))
        if thin:
            print('  thin (once or twice):', ' | '.join(thin))
    print(f'\nTotal: {got} of {total} points of the official inventory found in what the learner says.')


if __name__ == '__main__':
    main(sys.argv[1])
