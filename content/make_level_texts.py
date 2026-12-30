#!/usr/bin/env python3
"""Write Stufe 1 continuous chapter texts in English, German, and Arabic."""
import json, pathlib

OUT = pathlib.Path(__file__).resolve().parent / "levels-texts.json"

def T(en, de, ar):
    return {"en": en, "de": de, "ar": ar}

# Each chapter is a list of (source label triple, paragraph triples).
CHAPTERS = {}

def add(cid, sections):
    CHAPTERS[cid] = sections

add("stufe-1/attention", [
(T("Psychology 2e · Attention", "Psychologie 2e · Aufmerksamkeit", "علم النفس 2e · الانتباه"),
 T("Attention is a narrow gate. The mind cannot take in every stream at once, so it chooses. What is not chosen often leaves only a thin trace. Multitasking usually means switching, and switching costs time and accuracy. A room that keeps bidding for the eyes will beat a tired promise to focus.",
   "Aufmerksamkeit ist ein enges Tor. Der Geist kann nicht jeden Strom zugleich aufnehmen, also wählt er. Was nicht gewählt wird, hinterlässt oft nur eine dünne Spur. Multitasking heißt meist Wechseln, und Wechseln kostet Zeit und Genauigkeit. Ein Raum, der ständig um die Augen bietet, schlägt ein müdes Versprechen, sich zu konzentrieren.",
   "الانتباه بوابة ضيقة. العقل لا يستوعب كل مجرى في آن، لذلك يختار. وما لا يختار كثيرا ما يترك أثرا رقيقا. تعدد المهام يعني غالبا التبديل، والتبديل يكلف وقتا ودقة. والغرفة التي تزايد باستمرار على العينين تهزم وعدا متعبا بالتركيز.")),
(T("Letters from a Stoic · Time", "Briefe an Lucilius · Zeit", "رسائل رواقية · الوقت"),
 T("Seneca adds the moral of the same fact. People guard money and leave hours unguarded. The theft is quiet: a visitor, a vanity, a vague readiness that never becomes work. If you do not choose what fills the hour, the loudest claim in the room will choose.",
   "Seneca fügt die Moral derselben Tatsache hinzu. Menschen hüten Geld und lassen Stunden unbewacht. Der Diebstahl ist leise: ein Besucher, eine Eitelkeit, eine vage Bereitschaft, die nie Arbeit wird. Wählst du nicht, was die Stunde füllt, wählt der lauteste Anspruch im Raum.",
   "ويضيف سينيكا أخلاق الواقعة نفسها. الناس يحرسون المال ويتركون الساعات بلا حراسة. السرقة هادئة: زائر وغرور واستعداد غامض لا يصير عملا. إذا لم تختر ما يملأ الساعة اختارها أعلى مطلب في الغرفة.")),
(T("Habits · Friction", "Gewohnheiten · Reibung", "العادات · الاحتكاك"),
 T("The practical close is design. Put the second screen away. Protect one block of time. Make the good path the easy path, because willpower is thin fuel and surroundings are thicker. Try this today: name the one gate you will keep for a single task, and remove one bidder.",
   "Der praktische Schluss ist Gestaltung. Leg den zweiten Bildschirm weg. Schütze einen Zeitblock. Mach den guten Weg zum leichten Weg, denn Willenskraft ist dünner Brennstoff und die Umgebung ist dicker. Probier heute: Nenne das eine Tor, das du für eine einzige Aufgabe hältst, und entferne einen Bieter.",
   "والخاتمة العملية تصميم. ضع الشاشة الثانية بعيدا. احم كتلة وقت. اجعل الطريق الجيد سهلا، لأن قوة الإرادة وقود رقيق والمحيط أثخن. جرّب اليوم: سم البوابة الواحدة التي ستحفظها لمهمة واحدة، وأزل مزايدا واحدا.")),
])

add("stufe-1/time", [
(T("Letters from a Stoic · Time", "Briefe an Lucilius · Zeit", "رسائل رواقية · الوقت"),
 T("Seneca's sharp line is that life is not short so much as wasted. Hours leak through visitors, vanity, and days spent becoming ready. Time is the one property that cannot be replaced. A person who will not claim a piece of the day has already given it away.",
   "Senecas scharfer Satz lautet, das Leben sei nicht so sehr kurz wie vergeudet. Stunden rinnen durch Besucher, Eitelkeit und Tage, die mit Bereitwerden vergehen. Zeit ist der eine Besitz, der sich nicht ersetzen lässt. Wer kein Stück des Tages beansprucht, hat es schon weggegeben.",
   "جملة سينيكا الحادة أن الحياة ليست قصيرة بقدر ما هي مبددة. الساعات تتسرب عبر الزوار والغرور وأيام تمضي في الاستعداد. الوقت هو الملك الوحيد الذي لا يعوض. ومن لا يطالب بقطعة من اليوم فقد أعطاها أصلا.")),
(T("The Way to Wealth · Order", "Der Weg zum Wohlstand · Ordnung", "طريق الثروة · النظام"),
 T("Franklin treats order as a craft. A place for things and a time for acts saves the attention that disorder spends before work begins. A kept appointment is a quiet form of wealth. The day becomes usable when it has a shape.",
   "Franklin behandelt Ordnung als Handwerk. Ein Platz für Dinge und eine Zeit für Taten spart die Aufmerksamkeit, die Unordnung ausgibt, bevor die Arbeit beginnt. Ein gehaltener Termin ist eine stille Form von Wohlstand. Der Tag wird brauchbar, wenn er eine Gestalt hat.",
   "يعامل فرانكلين النظام حرفة. مكان للأشياء ووقت للأفعال يوفر الانتباه الذي تنفقه الفوضى قبل بدء العمل. والموعد المحفوظ شكل هادئ من الثروة. ويصير اليوم صالحا حين يكون له شكل.")),
(T("Meditations · Morning", "Selbstbetrachtungen · Morgen", "التأملات · الصباح"),
 T("Marcus starts the morning by expecting friction, not by hoping the day will be easy. Preparation is not gloom. It keeps surprise from spending the first hour. Ask yourself what the day is likely to demand, and which hour you will refuse to give away.",
   "Mark Aurel beginnt den Morgen mit erwarteter Reibung, nicht mit der Hoffnung, der Tag werde leicht. Vorbereitung ist keine Schwermut. Sie hindert die Überraschung daran, die erste Stunde auszugeben. Frag dich, was der Tag wahrscheinlich verlangt, und welche Stunde du nicht weggeben willst.",
   "يبدأ ماركوس الصباح بتوقع الاحتكاك لا بأمل أن يكون اليوم سهلا. الاستعداد ليس كآبة. إنه يمنع المفاجأة من إنفاق الساعة الأولى. اسأل نفسك ماذا سيطلب اليوم على الأرجح، وأي ساعة سترفض إعطاءها.")),
])

add("stufe-1/habits", [
(T("Habits · Identity", "Gewohnheiten · Identität", "العادات · الهوية"),
 T("A goal describes a later result. A habit describes the person who shows up today. One page on an ordinary night is a vote. Enough votes, and the identity stops feeling theatrical. The useful unit is small enough to survive a tired evening.",
   "Ein Ziel beschreibt ein späteres Ergebnis. Eine Gewohnheit beschreibt den Menschen, der heute erscheint. Eine Seite an einem gewöhnlichen Abend ist eine Stimme. Genug Stimmen, und die Identität fühlt sich nicht mehr theatralisch an. Die nützliche Einheit ist klein genug, um einen müden Abend zu überleben.",
   "الهدف يصف نتيجة لاحقة. والعادة تصف الشخص الذي يحضر اليوم. صفحة في ليلة عادية صوت. أصوات كافية، وتكف الهوية عن الشعور بأنها تمثيل. والوحدة النافعة صغيرة بما يكفي لتنجو من مساء متعب.")),
(T("Habits · Cue", "Gewohnheiten · Auslöser", "العادات · الإشارة"),
 T("A new act needs an old anchor, because remembering fails under load. After coffee, write three lines. Keep the new act small until the pair becomes one groove. Start tiny. Lengthen it only after the groove is real.",
   "Eine neue Tat braucht einen alten Anker, weil Erinnern unter Last versagt. Nach dem Kaffee drei Zeilen schreiben. Halte die neue Tat klein, bis das Paar eine Rille wird. Fang winzig an. Verlängere erst, wenn die Rille echt ist.",
   "الفعل الجديد يحتاج مرساة قديمة، لأن التذكر يفشل تحت الحمل. بعد القهوة اكتب ثلاثة أسطر. أبق الفعل الجديد صغيرا حتى يصير الزوجان أخدودا. ابدأ صغيرا. وطوله فقط بعد أن يصير الأخدود حقيقيا.")),
(T("Habits · Miss", "Gewohnheiten · Aussetzen", "العادات · الفوت"),
 T("One miss is weather. A second miss starts the habit of skipping. Repair it the next day with the smallest version, without a dramatic restart. Shame after a gap often produces a binge and then another collapse. Return quickly.",
   "Ein Aussetzen ist Wetter. Ein zweites beginnt die Gewohnheit des Auslassens. Repariere es am nächsten Tag mit der kleinsten Fassung, ohne dramatischen Neustart. Scham nach einer Lücke erzeugt oft einen Rausch und dann den nächsten Zusammenbruch. Kehr schnell zurück.",
   "الفوت الواحد طقس. والفوت الثاني يبدأ عادة التخطي. أصلحه في اليوم التالي بأصغر نسخة، بلا إعادة بدء درامية. الخجل بعد فجوة كثيرا ما ينتج فيضا ثم انهيارا آخر. عد سريعا.")),
])

add("stufe-1/enough", [
(T("Letters from a Stoic · Enough", "Briefe an Lucilius · Genug", "رسائل رواقية · الكفاية"),
 T("Seneca knew luxury and distrusted a race with no finish. Money can buy tools and time. It cannot buy a mind that knows enough. Without a chosen stopping rule, every gain becomes the new starting line.",
   "Seneca kannte den Luxus und misstraute einem Rennen ohne Ziel. Geld kann Werkzeuge und Zeit kaufen. Einen Geist, der Genug kennt, nicht. Ohne gewählte Stoppregel wird jeder Gewinn zur neuen Startlinie.",
   "عرف سينيكا الترف وارتاب في سباق بلا نهاية. المال يشتري أدوات ووقتا. ولا يشتري عقلا يعرف الكفاية. وبلا قاعدة توقف مختارة يصير كل مكسب خط البداية الجديد.")),
(T("The Way to Wealth · Leaks", "Der Weg zum Wohlstand · Lecks", "طريق الثروة · التسرب"),
 T("Franklin watches the leaks. Earning more fails if spending rises to swallow the raise. Pride buys display and then borrows to keep the display alive. What you do not waste becomes the reserve that lets you refuse a bad bargain.",
   "Franklin beobachtet die Lecks. Mehr verdienen scheitert, wenn die Ausgaben die Erhöhung schlucken. Stolz kauft Schau und borgt dann, um die Schau am Leben zu halten. Was du nicht vergeudest, wird die Reserve, mit der du ein schlechtes Geschäft ablehnen kannst.",
   "يراقب فرانكلين التسرب. كسب المزيد يفشل إذا ابتلع الإنفاق الزيادة. والكبرياء يشتري المظهر ثم يقترض ليبقيه حيا. وما لا تبدده يصير الاحتياط الذي يدعك ترفض صفقة سيئة.")),
(T("Principles of Economics · Scarcity", "Volkswirtschaft · Knappheit", "مبادئ الاقتصاد · الندرة"),
 T("Scarcity forces a choice. The real cost of a thing is the next best thing you give up. If you cannot name what you trade away, you are drifting. Ask yourself what would count as enough this month, and which hour or purchase fails that test.",
   "Knappheit erzwingt eine Wahl. Die wahren Kosten einer Sache sind das Nächstbeste, das du aufgibst. Kannst du nicht nennen, was du weggibst, treibst du. Frag dich, was diesen Monat als genug gelten würde, und welche Stunde oder welcher Kauf diese Probe nicht besteht.",
   "الندرة تفرض اختيارا. والكلفة الحقيقية للشيء هي أفضل شيء تال تتخلى عنه. إذا لم تستطع تسمية ما تتنازل عنه فأنت تنجرف. اسأل نفسك ما الذي يعد كافيا هذا الشهر، وأي ساعة أو شراء يسقط في هذا الاختبار.")),
])

add("stufe-1/pause", [
(T("Enchiridion · Impressions", "Handbüchlein · Eindrücke", "المختصر · الانطباعات"),
 T("Epictetus says people are disturbed by views, not by things themselves. The first picture arrives fast and asks for a signature. A short pause turns a verdict back into an appearance you can test. Do not sign the first feeling that shouts.",
   "Epiktet sagt, Menschen würden von Ansichten beunruhigt, nicht von den Dingen selbst. Das erste Bild kommt schnell und verlangt eine Unterschrift. Eine kurze Pause macht aus dem Urteil wieder eine Erscheinung, die du prüfen kannst. Unterschreibe nicht das erste Gefühl, das schreit.",
   "يقول إبكتاتوس إن الناس يضطربون بالآراء لا بالأشياء نفسها. الصورة الأولى تصل سريعا وتطلب توقيعا. ووقفة قصيرة تعيد الحكم ظهورا يمكن اختباره. لا توقع أول شعور يصرخ.")),
(T("Meditations · Opinion", "Selbstbetrachtungen · Meinung", "التأملات · الرأي"),
 T("Marcus separates the event from the sentence you paste onto it. The delay is a fact. The story that you are ruined is a second event. Change the opinion and the weight changes. Ask what happened, and what sentence you added.",
   "Mark Aurel trennt das Ereignis vom Satz, den du daraufklebst. Die Verzögerung ist eine Tatsache. Die Geschichte, du seist ruiniert, ist ein zweites Ereignis. Ändere die Meinung, und das Gewicht ändert sich. Frag, was geschehen ist und welchen Satz du hinzugefügt hast.",
   "يفصل ماركوس الحدث عن الجملة التي تلصقها عليه. التأخير واقعة. وقصة أنك حطمت حدث ثان. غيّر الرأي يتغير الثقل. اسأل ماذا حدث، وأي جملة أضفت.")),
(T("Clear thinking · Claim", "Klares Denken · Behauptung", "التفكير الواضح · الدعوى"),
 T("Clear thinking writes the claim in one plain sentence, without the mood around it. Then it asks what must be true and what would wound it. Feelings can start the inquiry. They cannot finish it. Try this today: rewrite one strong opinion as a single testable sentence.",
   "Klares Denken schreibt die Behauptung in einem schlichten Satz, ohne die Stimmung darum. Dann fragt es, was wahr sein muss und was sie verwunden würde. Gefühle können die Untersuchung beginnen. Beenden können sie sie nicht. Probier heute: Schreib eine starke Meinung als einen prüfbaren Satz neu.",
   "التفكير الواضح يكتب الدعوى في جملة صريحة بلا المزاج حولها. ثم يسأل ما يجب أن يصح وما الذي يجرحها. المشاعر تبدأ التحقيق ولا تنهيه. جرّب اليوم: أعد كتابة رأي قوي كجملة واحدة قابلة للاختبار.")),
])

add("stufe-1/work", [
(T("Maxims · Next step", "Maximen · Nächster Schritt", "حكم · الخطوة التالية"),
 T("Goethe keeps returning from grand theory to the nearest task. Knowing is not yet doing. A beautiful plan that never touches material stays a dream. The door is the next doable thing, not the finished masterpiece.",
   "Goethe kehrt von der großen Theorie immer wieder zur nächsten Aufgabe zurück. Wissen ist noch kein Tun. Ein schöner Plan, der nie Stoff berührt, bleibt ein Traum. Die Tür ist das nächste machbare Ding, nicht das fertige Meisterwerk.",
   "يعود غوته من النظرية الكبرى إلى أقرب مهمة. المعرفة ليست بعد فعلا. والخطة الجميلة التي لا تمس مادة تبقى حلما. الباب هو الشيء التالي الممكن لا التحفة المكتملة.")),
(T("Maxims · Begin", "Maximen · Anfang", "حكم · البداية"),
 T("A first attempt can be corrected. A postponed attempt teaches nothing. Begin before the mood is perfect. Twelve honest minutes beat another hour of preparation that never starts.",
   "Ein erster Versuch lässt sich berichtigen. Ein verschobener Versuch lehrt nichts. Fang an, bevor die Stimmung vollkommen ist. Zwölf ehrliche Minuten schlagen eine weitere Stunde Vorbereitung, die nie beginnt.",
   "المحاولة الأولى يمكن تصحيحها. والمحاولة المؤجلة لا تعلم شيئا. ابدأ قبل أن يكتمل المزاج. اثنتا عشرة دقيقة صادقة تهزم ساعة أخرى من استعداد لا يبدأ.")),
(T("The Way to Wealth · Industry", "Der Weg zum Wohlstand · Fleiß", "طريق الثروة · الاجتهاد"),
 T("Franklin's plain counsel is to show up before luck arrives. Fortune favors the person already at the bench. Small finished tasks become a reputation. Try this today: finish one small task before you open a feed.",
   "Franklins schlichter Rat ist, da zu sein, bevor das Glück kommt. Das Glück begünstigt den, der schon an der Werkbank steht. Kleine fertige Aufgaben werden ein Ruf. Probier heute: Bring eine kleine Aufgabe zu Ende, bevor du einen Feed öffnest.",
   "نصيحة فرانكلين الواضحة أن تحضر قبل أن يصل الحظ. الحظ يحابي من يقف أصلا عند المقعد. والمهام الصغيرة المنجزة تصير سمعة. جرّب اليوم: أنهِ مهمة صغيرة قبل أن تفتح سيلا.")),
])

add("stufe-1/money", [
(T("The Way to Wealth · Credit", "Der Weg zum Wohlstand · Kredit", "طريق الثروة · الائتمان"),
 T("Franklin treats easy credit as borrowed future hours. It feels like extra income and is someone else's claim on later work. A missed day becomes shame and a second job. Borrow for a tool that earns, not for a costume that fades. Write down what you owe.",
   "Franklin behandelt leichten Kredit als geborgte künftige Stunden. Er fühlt sich wie Extra-Einkommen an und ist der Anspruch eines anderen auf spätere Arbeit. Ein versäumter Tag wird zu Scham und einem zweiten Beruf. Leihe für ein Werkzeug, das verdient, nicht für ein Kostüm, das verblasst. Schreib auf, was du schuldest.",
   "يعامل فرانكلين الائتمان السهل ساعات مستقبل مستعارة. يبدو دخلا إضافيا وهو مطالبة غيرك بعمل لاحق. واليوم الفائت يصير خجلا وعملا ثانيا. اقترض لأداة تكسب لا لزي يبهت. اكتب ما عليك.")),
(T("The Wealth of Nations · Price", "Wohlstand der Nationen · Preis", "ثروة الأمم · السعر"),
 T("Smith treats a price as compressed news. It tells makers what is wanted and buyers what is scarce. A rising price hurts and also asks people to waste less. Ask what the price is saying before you fight it.",
   "Smith behandelt einen Preis als verdichtete Nachricht. Er sagt Herstellern, was gewünscht wird, und Käufern, was knapp ist. Ein steigender Preis tut weh und bittet zugleich, weniger zu vergeuden. Frag, was der Preis sagt, bevor du ihn bekämpfst.",
   "يعامل سميث السعر خبرا مضغوطا. يخبر الصانعين بما يراد والمشترين بما يندر. والسعر الصاعد يؤلم ويطلب أيضا تبديدا أقل. اسأل ماذا يقول السعر قبل أن تحاربه.")),
(T("Principles of Economics · Compound", "Volkswirtschaft · Zinseszins", "مبادئ الاقتصاد · التراكم"),
 T("Small repeats become large when gains stay in place. Fees and debt interest compound against you. The early years look quiet, which is why people wait for a heroic sum. Start or continue one small repeat today.",
   "Kleine Wiederholungen werden groß, wenn Gewinne liegen bleiben. Gebühren und Schuldzinsen wachsen gegen dich. Die frühen Jahre wirken still, darum warten Menschen auf eine heldenhafte Summe. Beginne oder halte heute eine kleine Wiederholung.",
   "التكرار الصغير يصير كبيرا حين تبقى المكاسب. والرسوم وفائدة الدين تتراكم ضدك. السنوات الأولى تبدو هادئة لذلك ينتظر الناس مجموعا بطوليا. ابدأ أو واصل اليوم تكرارا صغيرا.")),
])

add("stufe-1/learning", [
(T("Psychology 2e · Learning", "Psychologie 2e · Lernen", "علم النفس 2e · التعلم"),
 T("Rereading feels familiar, and familiarity is not mastery. Spread practice beats one long night. The strain of pulling knowledge out is the learning, not a sign that learning failed. Test yourself once before you feel ready.",
   "Wiederlesen fühlt sich vertraut an, und Vertrautheit ist kein Können. Verteiltes Üben schlägt eine lange Nacht. Die Mühe, Wissen hervorzuholen, ist das Lernen, kein Zeichen des Scheiterns. Prüfe dich einmal, bevor du dich bereit fühlst.",
   "إعادة القراءة تبدو مألوفة، والألفة ليست إتقانا. والممارسة الموزعة تهزم ليلة طويلة. ومشقة إخراج المعرفة هي التعلم لا علامة فشله. اختبر نفسك مرة قبل أن تشعر أنك مستعد.")),
(T("Psychology 2e · Memory", "Psychologie 2e · Gedächtnis", "علم النفس 2e · الذاكرة"),
 T("Memory rebuilds. It does not replay a file. A confident recollection can still be wrong. Close the page and write what you can still recall. The gap you find is the place to work.",
   "Gedächtnis baut neu. Es spielt keine Datei ab. Eine sichere Erinnerung kann trotzdem falsch sein. Schließ die Seite und schreib auf, woran du dich noch erinnerst. Die Lücke, die du findest, ist der Ort zum Arbeiten.",
   "الذاكرة تبني ولا تعيد عرض ملف. والذكرى الواثقة قد تكون خاطئة. أغلق الصفحة واكتب ما ما زلت تذكره. والفجوة التي تجدها هي موضع العمل.")),
(T("Letters from a Stoic · Practice", "Briefe an Lucilius · Übung", "رسائل رواقية · التمرين"),
 T("Seneca mocks the student who collects sayings and never tests them. A sentence that stays on the tongue is entertainment. Philosophy must change a day. Write one moment you were captured, and the cleaner move.",
   "Seneca verspottet den Schüler, der Sprüche sammelt und sie nie prüft. Ein Satz, der auf der Zunge bleibt, ist Unterhaltung. Philosophie muss einen Tag ändern. Schreib einen Moment auf, in dem du gefangen warst, und den klareren Zug.",
   "يسخر سينيكا من الطالب الذي يجمع الأقوال ولا يختبرها. الجملة التي تبقى على اللسان ترفيه. والفلسفة يجب أن تغير يوما. اكتب لحظة أسرتك فيها والحركة الأنظف.")),
])

add("stufe-1/others", [
(T("Letters from a Stoic · Friendship", "Briefe an Lucilius · Freundschaft", "رسائل رواقية · الصداقة"),
 T("Seneca wants a friend with whom you can be unfinished and still honest. A circle that only applauds is a mirror, not a school. Become that kind of person before you demand one. Tell one trusted person one true thing you usually soften.",
   "Seneca will einen Freund, bei dem du unfertig und trotzdem ehrlich sein kannst. Ein Kreis, der nur applaudiert, ist ein Spiegel, keine Schule. Werde selbst so ein Mensch, bevor du einen verlangst. Sag einem vertrauten Menschen eine wahre Sache, die du sonst abmilderst.",
   "يريد سينيكا صديقا تكون عنده غير مكتمل وتبقى صادقا. الحلقة التي تصفق فقط مرآة لا مدرسة. كن هذا الشخص قبل أن تطلبه. وقل لشخص تثق به شيئا صادقا تلطفّه عادة.")),
(T("Meditations · Common work", "Selbstbetrachtungen · Gemeinsame Arbeit", "التأملات · العمل المشترك"),
 T("Marcus says a person is made for shared work, like a hand for the body. Private sulking withdraws a part the whole needs. Do one useful thing for the group without announcing it.",
   "Mark Aurel sagt, der Mensch sei für gemeinsame Arbeit gemacht, wie die Hand für den Leib. Privates Schmollen entzieht einen Teil, den das Ganze braucht. Tu etwas Nützliches für die Gruppe, ohne es anzukündigen.",
   "يقول ماركوس إن الإنسان صنع للعمل المشترك كما صنعت اليد للجسد. والتذمر الخاص يسحب جزءا يحتاجه الكل. افعل شيئا نافعا للجماعة دون أن تعلنه.")),
(T("Clear thinking · Other side", "Klares Denken · Andere Seite", "التفكير الواضح · الطرف الآخر"),
 T("A cheap debate wins by flattening the opponent. Clear thinking rebuilds the strongest version of the other view. If they would not nod, you do not understand the disagreement yet. State one opposing view so well that its holder would agree.",
   "Eine billige Debatte gewinnt, indem sie den Gegner platt macht. Klares Denken baut die stärkste Fassung der anderen Sicht neu. Wenn sie nicht nicken würden, verstehst du den Streit noch nicht. Trag eine Gegenansicht so gut vor, dass ihr Träger zustimmen würde.",
   "الجدل الرخيص يكسب بتسطيح الخصم. والتفكير الواضح يعيد بناء أقوى صورة للرأي الآخر. إذا لم يومئوا فأنت لم تفهم الخلاف بعد. اعرض رأيا معارضا حتى يوافق صاحبه.")),
])

add("stufe-1/stress", [
(T("Psychology 2e · Stress", "Psychologie 2e · Stress", "علم النفس 2e · التوتر"),
 T("A short alarm prepares the body to act. Trouble starts when the alarm does not switch off. Naming the stressor is already a small recovery of control. Ask what exactly the pressure is, and which part you can move today.",
   "Ein kurzer Alarm bereitet den Körper aufs Handeln vor. Ärger beginnt, wenn der Alarm nicht abschaltet. Den Auslöser zu benennen ist schon eine kleine Rückgewinnung von Kontrolle. Frag, was genau der Druck ist und welchen Teil du heute bewegen kannst.",
   "الإنذار القصير يهيئ الجسد للعمل. والضرر يبدأ حين لا ينطفئ الإنذار. وتسمية مصدر التوتر استرداد صغير للسيطرة. اسأل ما الضغط بالضبط، وأي جزء تستطيع تحريكه اليوم.")),
(T("Enchiridion · Two lists", "Handbüchlein · Zwei Listen", "المختصر · القائمتان"),
 T("Epictetus splits the world into what is up to you and what is not. Judgment and choice are yours. Body, office, and reputation are on loan. Before a worry, write which list it belongs to. Spend force only where force can land.",
   "Epiktet teilt die Welt in das, was bei dir liegt, und das, was nicht bei dir liegt. Urteil und Wahl gehören dir. Körper, Amt und Ruf sind geliehen. Schreib vor einer Sorge auf, zu welcher Liste sie gehört. Setze Kraft nur dort ein, wo sie ankommen kann.",
   "يقسم إبكتاتوس العالم إلى ما بيدك وما ليس بيدك. الحكم والاختيار لك. والجسد والمنصب والسمعة عارية. قبل همّ اكتب إلى أي قائمة ينتمي. وأنفق القوة حيث يمكن أن تصل فقط.")),
(T("Habits · Review", "Gewohnheiten · Prüfung", "العادات · المراجعة"),
 T("When a habit fails, review the system, not your worth. Ask whether the cue was missing or the act was too big. A ten-minute check can move the cue or shrink the act. You are tuning a tool, not putting yourself on trial.",
   "Scheitert eine Gewohnheit, prüfe das System, nicht deinen Wert. Frag, ob der Auslöser fehlte oder die Tat zu groß war. Eine Prüfung von zehn Minuten kann den Auslöser verschieben oder die Tat verkleinern. Du stimmst ein Werkzeug, du stellst dich nicht vor Gericht.",
   "حين تفشل عادة راجع النظام لا قيمتك. اسأل هل غابت الإشارة أو كان الفعل كبيرا. وفحص من عشر دقائق ينقل الإشارة أو يصغر الفعل. أنت تضبط أداة لا تحاكم نفسك.")),
])

def words(text):
    return len(text.split())

def main():
    out = {}
    for cid, sections in CHAPTERS.items():
        out[cid] = {}
        for lang in ("en", "de", "ar"):
            packed = []
            total = 0
            for source, para in sections:
                packed.append({"source": source[lang], "text": para[lang]})
                total += words(para[lang])
            if total > 27000:
                raise SystemExit(f"{cid} {lang} exceeds 27000 words")
            out[cid][lang] = {"sections": packed, "words": total}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT.name} with {len(out)} Stufe 1 chapters")
    for cid, langs in out.items():
        print(cid, {lang: langs[lang]["words"] for lang in langs})

if __name__ == "__main__":
    main()
