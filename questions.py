"""Two original CorePrep forms. The order here also defines the mock sequence."""
SKILLS = ['Speaking','Writing','Reading','Listening']
MINUTES = [32,28,31,29]
# key, skill, title, instructions
TYPES = {
'ra': (0,'Read Aloud','Read the passage aloud. Use punctuation to guide your pauses.'),
'rs': (0,'Repeat Sentence','Listen carefully, then repeat the sentence exactly as you heard it.'),
'di': (0,'Describe Image','Study the chart, then describe its main features and comparisons in detail.'),
'rt': (0,'Respond to a Situation','Read and listen to the situation. Say what you would say directly to the person.'),
'as': (0,'Answer Short Question','Listen to the question and answer with one or a few words.'),
'sw': (1,'Summarize Written Text','Summarize the main ideas in your own words. Write 25–50 words in 10 minutes.'),
'em': (1,'Write Email','Write an email in 9 minutes. Aim for 80–120 words and address all three points.'),
'rw': (2,'Reading & Writing: Fill in the Blanks','Choose the word that best completes each gap in the passage.'),
'rm': (2,'Multiple Choice, Multiple Answers','Read the passage and select all correct answers. Incorrect selections cost points.'),
'ro': (2,'Reorder Paragraph','Move the sentences into a coherent paragraph. Use the arrows or drag the rows.'),
'rb': (2,'Fill in the Blanks','Place one word in each blank. Select a word and then a blank, or drag it into place. You will have words left over.'),
'rc': (2,'Multiple Choice, Single Answer','Read the passage and select the best answer.'),
'ss': (3,'Summarize Spoken Text','Listen and summarize the key points in 20–30 words. You have 8 minutes, including the recording.'),
'lm': (3,'Multiple Choice, Multiple Answers','Listen and select all correct answers. Incorrect selections cost points.'),
'lb': (3,'Fill in the Blanks','Listen and type the missing words exactly as spoken. Check your spelling.'),
'lc': (3,'Multiple Choice, Single Answer','Listen and select the best answer.'),
'mw': (3,'Select Missing Word','Listen to the recording. Choose the ending replaced by a beep.'),
'hi': (3,'Highlight Incorrect Words','Select words in the transcript that differ from the recording. Incorrect selections cost points.'),
'wd': (3,'Write from Dictation','Listen carefully, then type the complete sentence exactly as you heard it.'),
}
SPEECH={'ra':(35,40),'rs':(0,40),'di':(25,40),'rt':(20,40),'as':(0,10)}
LENGTHS={'sw':(25,50,600),'em':(80,120,540),'ss':(20,30,480)}
BANK={}
def build(form):
    import random
    rng=random.Random(form+456)
    def add(t, **kw):
        n=1+sum(k.startswith(str(form)+t) for k in BANK)
        key=f'{form}{t}{n}'
        skill,name,guide=TYPES[t]
        q=dict(id=key,skill=skill,type=t,title=name,guide=guide,**kw)
        if t in SPEECH: q.update(prep=SPEECH[t][0],limit=SPEECH[t][1])
        if t in LENGTHS: q.update(low=LENGTHS[t][0],high=LENGTHS[t][1],seconds=LENGTHS[t][2])
        BANK[key]=q
    if form>2:
        from extra_forms import build_extra
        return build_extra(form,add)
    def lines(s):
        return s.strip().splitlines()
    def choose(a,b):
        return lines(a if form==1 else b)
    for p in choose("""
Many public libraries now lend much more than books. A library card may give you access to a sewing machine, a collection of garden tools or even a telescope. Sharing equipment makes it possible to try a new hobby before spending money on supplies.
A neighbourhood bakery used to close just as the evening train arrived. After speaking to commuters, the owner shifted the opening hours by thirty minutes. Sales increased almost immediately, even though the shop stayed open for exactly the same number of hours each day.
Before heading out for a winter walk, take a moment to check the trail conditions. A path that appears dry near the entrance may be icy under the trees, where sunlight rarely reaches the ground.
For years, a strip of land between two apartment buildings remained empty. Last spring, residents turned it into a community garden. While the first harvest was modest, neighbours say the real benefit has been getting to know one another.
Some people remember information more easily when they explain it to somebody else. Choosing simple words forces the speaker to organize ideas and notice gaps in their understanding. A short conversation can therefore be a useful way to review a difficult topic.
At the railway museum, volunteers are recording the stories of retired station workers. These interviews reveal details that official records often leave out, from the sound of the morning shift to the friendships formed over a cup of tea.
""","""
Municipal swimming pools are testing a new reservation system. Half of the lanes can be booked in advance, while the rest remain available to visitors who arrive without a booking. Staff will review the arrangement at the end of the summer.
When a local restaurant replaced its printed menu with a digital one, customers had mixed reactions. Some liked seeing photographs of each dish. Others missed being able to compare all the options on a single page.
Unlike most trees in this region, the eastern larch loses its needles each autumn. Just before they fall, the needles turn a brilliant shade of yellow. This unusual display lasts only a few weeks.
The repair workshop began with a single table in a school gym. Today, more than twenty volunteers meet each month to help people fix damaged household items and learn practical skills in the process.
Working from home has changed the way many people use their kitchens. A table that once served mainly as a place for meals may now double as a desk, a classroom or a meeting space.
A small island off the coast is accessible on foot twice a day. Visitors must pay close attention to the tide schedule because the sandy path connecting the island to the mainland can disappear beneath the water in minutes.
"""): add('ra',text=p,ref=p)
    for s in choose("""
Please leave your bicycle near the main entrance.
The next train will arrive in about fifteen minutes.
Could you send me the updated schedule by Friday afternoon?
All visitors must sign in before entering the building.
We had to postpone the meeting because of the storm.
There is a quiet study area on the second floor.
I thought the new branch was supposed to open yesterday.
The price includes breakfast and a guided tour of the harbour.
If you have already registered online, you can skip the line.
Some of the books we ordered have not arrived yet.
Please remember to bring a copy of your confirmation email.
""","""
The afternoon workshop has moved to a larger room.
We usually take a short break after the first hour.
Is there a place nearby where I can print this form?
Our delivery driver will call you before leaving the warehouse.
The last bus leaves the station just after midnight.
Please return the keys to reception when you check out.
Most of the shops on this street are closed on Mondays.
I can cover your shift if you are still feeling unwell.
The museum offers free admission on the first Sunday of every month.
You can collect your order as soon as you receive a message.
Would you mind turning down the music while I make a call?
"""): add('rs',audio=s,ref=s)
    for row in choose("""
Trips to work by mode|Percentage of commuters|Car,Bus,Walk,Bike,Train|42,23,15,8,12
Community pool attendance|Visits per month|May,Jun,Jul,Aug,Sep|210,350,580,490,240
Book loans by category|Loans in March|Fiction,History,Science,Travel,Art|460,180,230,120,95
""","""
Weekend market sales|Revenue in dollars|Fruit,Bread,Flowers,Cheese,Juice|750,540,290,410,180
Enrolment in evening classes|Students by year|2021,2022,2023,2024,2025|110,135,125,185,215
Household water use|Percentage of daily use|Bathing,Toilet,Laundry,Dishes,Other|32,25,18,12,13
"""):
        name,unit,labels,vals=row.split('|')
        values=list(map(int,vals.split(',')))
        labels=labels.split(',')
        ref=f"{name} ({unit}). "+', '.join(f'{k} {v}' for k,v in zip(labels,values))+'. Compare the highest and lowest values.'
        add('di',chart=dict(name=name,unit=unit,labels=labels,values=values),ref=ref)
    for row in choose("""
You promised to help a friend move on Saturday morning, but your manager has asked you to work until noon. Call your friend, explain what happened and offer another way to help.|Hi, I am sorry I cannot make it on Saturday morning. I have been asked to work until noon. Could I come over at one instead? I can bring my car and help you unpack.
Your neighbour has left several boxes in the shared hallway. You need to get a stroller through. Explain the problem politely and suggest a solution.|Hi, could we move the boxes to one side? There is not enough room for my stroller. I could help you carry them to the storage room if that works for you.
You have booked a quiet meeting room at the library, but another group is using it. Speak to a member of staff and ask for help.|Excuse me, I reserved the quiet room for this afternoon, but another group is still using it. Could you check my booking and help me find an available room?
""","""
Your colleague has offered to drive you to a conference tomorrow. You have just found out that you need to arrive early. Thank your colleague and discuss the change.|Thanks for offering me a ride. The organizers need me there by eight to set up. Would it be possible to leave earlier? If that is inconvenient, I can take the train.
The soup you ordered in a restaurant arrived cold. Get the attention of the server, explain what is wrong and ask for a solution.|Excuse me, my soup seems to be cold. Would you mind heating it up or bringing me a fresh bowl? I would appreciate it.
Your cousin wants to borrow your laptop for a week, but you use it for work every day. Explain why this is difficult and suggest another option.|I would love to help, but I need my laptop every day for work. Could you use it in the evenings instead? The library also lends laptops for a week.
"""):
        p,r=row.split('|');add('rt',text=p,audio=p,ref=r)
    for row in choose("""
What instrument do you use to measure your body temperature?|Thermometer
What do you call the person who cuts and styles your hair?|Hairdresser or barber
Which day of the week comes immediately before Friday?|Thursday
What do you call a book that lists words and explains their meanings?|Dictionary
If a meeting starts at noon and lasts one hour, what time does it end?|One in the afternoon
""","""
What do we call a person who flies an airplane?|Pilot
Which season comes after spring and before autumn?|Summer
What piece of furniture do you sleep on at night?|Bed
If you divide an apple into two equal pieces, what is each piece called?|A half
What do you normally use to protect your head when riding a bicycle?|Helmet
"""):
        p,r=row.split('|');add('as',audio=p,ref=r)
    if form==1:
        add('sw',text="""For many years, the public library in Elm Park closed at six in the evening. A survey showed that many residents who worked outside the neighbourhood could rarely reach it before closing time. Instead of hiring additional staff, the library decided to open two hours later on Tuesdays and Thursdays and stay open until eight on those days.

After three months, the number of visitors on those two days had increased by nearly a third. Evening visitors borrowed books, attended language classes and used the public computers. However, some older residents were disappointed to lose their regular morning meeting space. A nearby community centre has now agreed to host their meetings at no charge. The library plans to keep the revised schedule for another year.""",ref="Elm Park library shifted its Tuesday and Thursday hours to accommodate commuters, increasing visits by nearly a third, while a community centre offered displaced morning groups a free meeting space.")
    else:
        add('sw',text="""A school cafeteria used to prepare the same number of meals every weekday, even though demand varied considerably. On some afternoons, staff threw away trays of food. On others, popular dishes sold out before the final lunch period. To address both problems, students were invited to order lunch the previous evening using a simple online form.

The kitchen now prepares the requested meals and keeps a small reserve for students who have not ordered. During the first term, the amount of food discarded fell by almost half. The money saved allowed the school to add fresh fruit to every lunch without raising prices. Families without internet access can place orders by telephone or at the school office.""",ref="By introducing advance lunch orders and keeping a small reserve, the school nearly halved food waste and saved enough money to provide fresh fruit without raising prices.")
    for row in choose("""
Your apartment has been unusually cold for ten days. Write to the property manager about the heating problem.|Describe the temperature and how long the issue has lasted.|Explain how it affects you at home.|Request a repair and give your availability.|Dear Property Manager,~~I am writing to report a problem with the heating in my apartment. For the past ten days, the temperature has stayed around ten degrees Celsius, even with the thermostat turned up.~~My partner and I both work from home, and the cold makes it difficult to concentrate during meetings. Could you please arrange for a technician to inspect the heating as soon as possible? We are available any weekday between nine and five. Please let me know when to expect the visit.~~Kind regards,~Sam
You recently attended a photography workshop. Write to the organizer about your experience.|Mention what you enjoyed.|Describe a difficulty you encountered.|Suggest an improvement for the next session.|Dear Workshop Team,~~Thank you for organizing the photography class last weekend. I especially enjoyed learning how to capture movement in low light. The examples made the camera settings much easier to understand.~~Unfortunately, I found it difficult to follow the outdoor demonstration because several people were standing in front of the instructor. Could you divide us into smaller groups for the next session? That would give everyone a chance to see the controls and practise the technique.~~I look forward to joining another class.~~Best wishes,~Alex
""","""
Your workplace is moving to a new office. Write to your team leader about the new commute.|Describe the transport problem.|Propose a change to your working hours.|Explain how you will keep up with the team.|Dear Morgan,~~I am writing about our move to the new office next month. The first direct bus from my neighbourhood arrives at the building at nine fifteen, so I will have difficulty reaching my desk by nine.~~Would it be possible for me to start and finish thirty minutes later? I would still attend our daily meeting at ten and could check urgent messages on the bus. I would also be available to handle late customer calls.~~Thank you for considering my request.~~Kind regards,~Lee
A friend is visiting your city for the weekend. Write an email to help plan the visit.|Recommend an activity.|Suggest where to meet and how to get there.|Explain what to bring in case of bad weather.|Hi Jamie,~~I am so glad you are coming to visit this weekend! I thought we could explore the waterfront market on Saturday morning. There are plenty of interesting stalls, and we can pick up something delicious for lunch.~~Let us meet outside the main station at ten. From your hotel, take the number six bus and get off at the last stop. The forecast looks a little wet, so bring a raincoat and some comfortable waterproof shoes.~~See you soon,~Taylor
"""):
        p,*goals,r=row.split('|');add('em',text=p,goals=goals,ref=r.replace('~','\n'))
    def blanks(t,src):
        import re
        for row in src:
            groups=[s.split('/') for s in re.findall(r'\[([^\]]+)\]',row)]
            text=re.sub(r'\[[^\]]+\]','___',row)
            ans=[g[0] for g in groups]
            if t=='rw':
                for group in groups: rng.shuffle(group)
                add(t,text=text,options=groups,answer=ans)
            elif t=='rb':
                words=sum(groups,[]);rng.shuffle(words)
                add(t,text=text,options=words,answer=ans)
            else:
                add(t,text=text,audio=re.sub(r'\[([^\]]+)\]',r'\1',row),answer=ans)
    blanks('rw',choose("""
The city plans to [expand/extendable/expansion/expansive] its cycle network this summer. The new paths will connect residential streets [to/over/during/across] the main shopping district. Officials expect the changes to [reduce/deduct/decline/fade] traffic congestion, particularly [during/among/within/along] the morning rush.
Although the building is more than a century old, its original wooden doors are still in excellent [condition/situation/position/status]. A local carpenter [restored/recovered/returned/repeated] them last year, taking care to [preserve/prevent/reserve/observe] the decorative details.
A reliable budget starts with an accurate [record/recording/recorder/recorded] of your spending. Small purchases can easily be [overlooked/overheard/overcome/overlaid], yet together they may [account/consider/demand/represent] for a surprisingly large share of your monthly expenses.
The new timetable comes into [effect/affect/effort/event] on Monday. Although most routes will remain unchanged, passengers are [advised/announced/explained/informed] to check departure times before they travel. Printed copies are available on [request/asking/demanding/require].
Researchers asked volunteers to keep a diary for two weeks. Those who took regular breaks reported [higher/taller/longer/deeper] levels of concentration. [However/Similarly/Because/Despite], the researchers cautioned that the sample was too small to draw firm [conclusions/endings/finishes/closures].
""","""
The community garden is run [entirely/entire/entirety/entitle] by volunteers. Each member is responsible [for/of/to/at] maintaining one plot. In return, members receive a share of the produce [grown/growing up/grew/grow] throughout the summer.
After months of debate, the council finally [reached/arrived/met/brought] an agreement on the design. Construction is [likely/possible/probable/possibly] to begin in April, provided that the necessary permits are [issued/committed/suspended/refused] on time.
A new exhibition [explores/experiences/expects/excludes] the relationship between art and technology. Visitors can interact with several displays, [including/contained/consist/amongst] a wall that changes colour in [response/replying/reactionary/returning] to sound.
The training course is designed to help employees [develop/invent/imagine/compose] practical communication skills. Participants work in pairs and take [turns/times/shifts/moves] leading short discussions. At the end, each person receives [constructive/constructed/construct/construction] feedback.
Coffee shops near the station once relied [heavily/heavy/heavier/heaviness] on morning commuters. As working patterns changed, many owners [adapted/adopted/approved/advised] their menus to attract lunchtime visitors. Some now offer discounts to customers who bring [their/them/they/theirs] own cups.
"""))
    def mc(t,src):
        for row in src:
            passage,ask,*opts=row.split('|')
            rng.shuffle(opts)
            ans=[i for i,s in enumerate(opts) if s.startswith('*')]
            add(t,ask=ask,options=[s.lstrip('*') for s in opts],answer=ans,
                **{('text' if t[0]=='r' else 'audio'):passage})
    mc('rm',choose("""
The new library card is free for anyone who lives or works in the county. Applicants must show identification and proof of a local address or employment. A digital card is issued immediately, but borrowing tools requires a physical card, which arrives by mail within five days. Books can be borrowed with either version.|Which statements are supported by the notice?|*A person employed in the county can qualify for a free card.|*A digital card can be used to borrow books immediately.|All cards must be collected in person.|Tools can be borrowed with a digital card alone.|Only residents may apply.
The museum offers free admission to children under twelve every day. On Thursday evenings, everyone can enter the permanent collection without charge. Temporary exhibitions still require a separate ticket. Visitors who book a guided tour online receive a discount at the café, but the discount cannot be used for souvenirs.|Which benefits are available?|*Children under twelve can enter the museum free on Saturdays.|*Online tour bookings include a café discount.|All exhibitions are free on Thursday evenings.|All visitors get a souvenir discount.|Guided tours are always free for children.
""","""
A local food cooperative offers two ways to collect orders. Members may pick up their baskets at the farm on Fridays or pay a small fee for Saturday delivery. Orders must be placed by Tuesday night. Although baskets normally include eggs, members can request an extra portion of vegetables instead at no additional cost.|What can members do?|*Collect a basket on Friday.|*Replace eggs with vegetables for free.|Order on Thursday for the same weekend.|Receive free home delivery.|Collect their basket on Sunday.
The walking club meets twice a month throughout the year. Beginners are welcome on the shorter route, which takes around an hour. The longer route involves several steep climbs and is intended for experienced walkers. Participants must carry their own water. Maps are supplied, but anyone wishing to borrow poles should reserve them in advance.|Which statements are correct?|*Participants need to bring water.|*Poles can be reserved in advance.|Maps must be purchased separately.|The club only meets in summer.|Both routes are designed for beginners.
"""))
    for row in choose("""
The town installed a set of rain gauges in local parks.|For the first year, volunteers read each gauge by hand every morning.|This daily routine proved difficult to maintain during winter.|To solve that problem, the town replaced the manual gauges with automatic ones.
A café owner noticed that many customers left their newspapers behind.|Rather than throw the papers away, she put them on a shelf by the door.|The shelf soon became a popular place to exchange reading material.|Encouraged by its success, she added a second shelf for books.
""","""
A group of students designed a simple device to measure noise levels.|They tested the first version in their school cafeteria.|The results of that trial revealed that the microphone was too sensitive.|After adjusting it, the students repeated the experiment in the same room.
The village once depended on a single ferry to reach the mainland.|When that vessel needed repairs, residents had no reliable way to travel.|The disruption persuaded the council to purchase a second boat.|Since its arrival, the village has enjoyed an uninterrupted service.
"""):
        parts=row.split('|');mix=parts.copy()
        while mix==parts: rng.shuffle(mix)
        add('ro',options=mix,answer=[mix.index(p) for p in parts])
    blanks('rb',choose("""
To [protect/replace] fragile items during a move, wrap them in soft material. Fill any empty [space/price] inside the box so that the contents cannot [shift] during transport. Mark the outside with a clear [label].
The walking tour begins at the main [entrance/distance] to the old fort. A guide will [lead/borrow] visitors through the narrow streets and explain the [history] of the buildings along the way.
A good night of sleep helps the brain [process/prevent] new information. Keeping a regular bedtime can improve sleep [quality/balance], while a quiet room reduces the [chance] of being disturbed.
Fresh herbs can add [flavour/effort] to a simple meal. To keep them fresh for longer, [trim/locate] the stems and place them in a glass of [water]. Change the liquid every two [days].
""","""
The market gives local artists an [opportunity/appointment] to display their work. Visitors can [purchase/measure] original pieces or watch a live [demonstration] of traditional techniques.
Before you [submit/allow] your application, check that each section is [complete/present] and that you have attached a recent [photograph]. Keep a copy for your own [records].
The coastal path offers wonderful [views/steps] of the harbour. Walkers should wear suitable [footwear/furniture] because parts of the trail become [slippery] after heavy rain.
The centre relies on public [donations/invitations] to care for injured animals. Trained staff [assess/exchange] each animal before deciding on a course of [treatment]. Most are eventually returned to the [wild].
"""))
    mc('rc',choose("""
In a trial at a busy intersection, pedestrians were given a five-second head start before cars received a green light. Drivers turning across the crossing could see people more easily. Although some motorists worried about delays, travel times were almost unchanged. The city has since introduced the same system at six other intersections.|Why did the city most likely expand the scheme?|*It made pedestrians more visible with little effect on travel times.|Drivers requested longer waits.|It eliminated the need for traffic lights.|It reduced the number of pedestrians.
Some stores now offer a small fee for returning empty containers. One shop found that people who returned jars were also likely to buy other items during their visit. Within a few months, the resulting sales more than covered the cost of the refunds.|What unexpected benefit did the shop discover?|*The scheme encouraged additional purchases.|Customers preferred plastic to glass.|Refunds reduced staff workloads.|Fewer people visited the shop.
""","""
A small theatre introduced tickets that allowed customers to attend any one performance during a week. Although these tickets cost slightly more than fixed-date seats, they sold out first. In a survey, customers frequently mentioned unpredictable work schedules and difficulty arranging childcare.|What does the survey suggest?|*Customers valued flexibility enough to pay extra.|Audiences preferred shorter plays.|Theatre tickets were generally too cheap.|Customers wanted performances to start earlier.
A group of neighbours planted trees on both sides of a busy road. They expected the trees to reduce traffic noise. Sound measurements taken a year later showed little change, although residents described the street as calmer and more pleasant to walk along.|Which conclusion best fits the findings?|*People can perceive an improvement without a measurable drop in noise.|Traffic noise was eliminated.|Fewer people used the street after planting.|The trees caused a sharp rise in noise.
"""))
    if form==1:
        add('ss',audio="When we first opened our community fridge, we expected most of the food to come from individual households. In fact, almost three quarters now comes from local shops. Each evening, volunteers visit bakeries and grocery stores to collect items that are still perfectly good but unlikely to sell the next day. They check the dates, label the food and place it in a large fridge outside the community centre. Anyone can take what they need without filling out a form. The fridge is open at all hours, which is especially helpful for people who work late. In our first six months, we kept more than two thousand kilograms of food out of the waste system. Our next goal is to install a second fridge near the train station.",ref="Volunteers collect surplus food mainly from local shops for a community fridge that reduces waste and lets anyone access free food around the clock.")
    else:
        add('ss',audio="For several years, our town offered free swimming lessons on weekday mornings. The instructors were excellent, and the pool was centrally located, but very few adults signed up. We contacted people who had expressed interest and found that most could not take time off work. So last autumn, we moved half of the lessons to Saturday afternoons and introduced a short evening class on Wednesdays. Within a month, every new session was full. We also discovered that many parents wanted to learn to swim but had nobody to look after their children. A local youth club now runs supervised games in the gym while the adults swim. These changes have doubled attendance without increasing the price of the programme.",ref="The town doubled attendance at free adult swimming lessons by adding evening and weekend sessions and providing supervised activities for children while parents swim.")
    mc('lm',choose("""
Before we leave for the island, I would like to remind everyone about a few practical details. The boat leaves at nine tomorrow morning, and boarding starts half an hour earlier. Please arrive in time to check in at the desk. You do not need to print your ticket. A copy on your phone is fine. The fare covers the crossing and a guided walk around the lighthouse, but it does not include lunch. There is a café on the island, although the queue can be quite long. I usually bring a sandwich. One more thing, the path can be muddy even in fine weather, so please wear shoes that you do not mind getting dirty. There will be plenty of time for photographs before we return. Please remember to check the departure time with the crew on the way out.|Which details does the guide confirm?|*A ticket displayed on a phone is acceptable.|*The guided walk is included in the fare.|The boat leaves at half past eight.|A free lunch is provided.|Visitors must wear new shoes.
We have had several questions about the changes to our office next month. First, nobody is losing a desk. We are simply moving the customer service team closer to the entrance so visitors will no longer have to walk through the entire building. The old reception area will become a quiet room where staff can make private telephone calls. We also considered replacing the kitchen with another meeting room, but the staff survey showed that people really value having somewhere to eat together. The kitchen will therefore remain exactly where it is. There will be a new notice board beside the door where you can post suggestions. The work will take place over two weekends, so there is no need to arrange to work from home. Please take your personal belongings home on Friday evening to make things easier for the movers.|What changes are planned?|*Customer service will move closer to the entrance.|*A space for private calls will be created.|Some desks will be removed.|The kitchen will become a meeting room.|All staff will work from home for two weeks.
""","""
Thank you for volunteering at the charity run this Sunday. When you arrive at the park, please report to the information tent near the fountain. We will give you a bright orange jacket and a map showing your position along the route. You can leave your bags in the tent, but please keep anything valuable with you. Your main job is to direct runners at corners and make sure they stay on the marked route. Medical support will be provided by a separate team. If somebody needs help, call the number on the back of your map. Remember to give the name of the nearest street so that the right team can reach you quickly. At the end of the race, return your jacket to the tent. You are welcome to keep the map and join us for a free lunch in the park.|What are volunteers expected to do?|*Direct runners along the route.|*Return the orange jacket after the event.|Provide medical treatment.|Bring a printed map.|Pay for their lunch.
The new evening course is intended for people who have never used a sewing machine before. We will start by showing you how to set up the machine and practise on small pieces of fabric. By the end of the course, everyone should have made a simple shopping bag. The college provides all the machines, and you can borrow scissors and measuring tapes during the class. You will, however, need to bring a metre of cotton fabric in a colour of your choice. Please do not buy anything expensive. An old cotton sheet will work just as well. The first session is on the third of May, and we will meet every Wednesday for six weeks. If you miss a lesson, the teacher can email you the instructions. A sample bag will also be on display near reception throughout the course.|What does the speaker say about the course?|*Beginners are welcome.|*Students should supply their own fabric.|Each student needs a personal sewing machine.|The project is a cotton shirt.|Missed lessons must be repeated in person.
"""))
    blanks('lb',choose("""
The city has opened a new [recycling] centre on the edge of town. It accepts a wide range of [materials], including paper, glass and small electrical items. Residents are asked to [separate] these items before arriving so that staff can direct them to the right area. The centre is open every day except Monday, and there is no charge for household waste. Please bring a document showing your current [address] when you visit for the first time.
If you are planning to visit the gardens this weekend, remember that the main [entrance] is closed for repairs. Please use the smaller gate beside the [station] instead. From there, follow the signs along the river until you reach the information desk. You can collect a free map or book a [guided] walk with one of our volunteers. The afternoon tours are particularly [popular], so it is a good idea to reserve a place in the morning.
A short walk after lunch can be a useful way to [restore] your energy before returning to work. You do not need any special [equipment] or a long break. Even ten minutes outside can make a difference. Some people prefer to walk alone, while others use the time to catch up with a [colleague]. The most important thing is to find a routine that fits your daily [schedule] and that you can follow on a regular basis.
""","""
Our annual book sale starts on Friday and continues through the [weekend]. Most books have been donated by local [residents], and all the money raised will support the reading club. We have a large selection of novels as well as books on travel, cooking and history. Please bring a bag for your [purchases], as we no longer provide plastic bags. There is a small [discount] for anyone buying more than five books at a time.
The first step in planning a successful group trip is to agree on a [budget]. Once you know how much everyone can spend, it becomes easier to compare different [destinations]. Remember to include the cost of meals and local transport as well as accommodation. It is also wise to set aside a little extra money for [unexpected] expenses. Sharing a simple list of costs in advance can help prevent [confusion] when it is time to pay.
A local school has turned part of its playground into an outdoor [classroom]. The area has wooden benches, a small pond and several raised beds where students grow [vegetables]. Teachers use the space for science lessons and creative writing activities. Parents helped with the initial [construction], and local businesses supplied most of the materials. The school hopes to open the garden to the wider [community] during the summer holidays and run a series of family workshops.
"""))
    mc('lc',choose("""
I started taking the bus to work because my car was being repaired. At first, I was annoyed that the journey took an extra twenty minutes. Then I realized I could use that time to read. By the time my car was ready, I had finished two novels that had been sitting on my shelf for months. Now I only drive on days when I need to carry heavy equipment, and I always keep a book in my bag.|Why does the speaker still take the bus?|*It offers time for reading.|It is faster than driving.|The car is still being repaired.|The bus carries heavy equipment for free.
Last year we advertised our language exchange as a formal class. Many people arrived expecting a teacher and a textbook. What we actually offer is an informal chance to talk with other learners over coffee. This year we have changed the wording on our posters so people know what to expect. We still meet in the same café every Tuesday evening, and there is no need to register in advance or pay a fee.|Why were the posters changed?|*To clarify the nature of the event.|To advertise a different venue.|To introduce a fee.|To recruit a professional teacher.
""","""
When I first started growing tomatoes on my balcony, I watered them every morning. The leaves soon turned yellow, and I assumed the plants needed more water. A neighbour suggested that I check the soil first. It was still wet under the surface, even on hot days. I started waiting until the top layer felt dry before watering again. Within a few weeks, the plants looked much healthier, and I picked my first tomatoes in July.|What was causing the problem?|*The plants were getting too much water.|The balcony was too dark.|The soil was too dry.|The plants needed larger pots.
Our local cinema used to show only recent releases. A few months ago, the manager invited customers to vote for an older film they would like to see on the big screen. The winning film sold out in less than a day. Since then, the cinema has held a vote every month. The manager says that the choice of films often surprises her, and she enjoys seeing people of different generations watching a favourite movie together.|What prompted the monthly votes?|*The success of the first screening chosen by customers.|A shortage of new films.|A change in management.|Lower ticket prices at other cinemas.
"""))
    mc('mw',choose("""
I used to work for a travel company, and I was responsible for planning detailed tours. When you visit a new city, it is tempting to plan every minute of the day. But some of my favourite discoveries have happened when I took a wrong turn or followed a street that looked interesting. That is why I always leave at least one afternoon completely|Which word completes the recording?|*unplanned|crowded|expensive|recorded
One of the best things about camping is the chance to enjoy a beautiful natural space away from the city. Before you leave the campsite, take a few minutes to walk around the area. Look under the picnic table and check the grass for small pieces of rubbish. The next group should find the site just as you found it, tidy and|Which word completes the recording?|*clean|distant|noisy|occupied
""","""
I live quite a long way from my office, so the journey is an important part of my day. The first train of the day is usually quiet, so I can almost always find a seat. By eight o'clock, however, the platform is full and there is barely room to stand. That is why I prefer to travel a little|Which word completes the recording?|*earlier|louder|further|slower
Many customers have been asking about the new bread that we introduced at the beginning of the month. Our bakery makes only a small number of these special loaves each morning. They are often gone before lunch. If you want to be sure there will be one waiting for you, we recommend that you place an order in|Which word completes the recording?|*advance|personality|reverse|public
"""))
    import re
    for row in choose("""
Every Saturday the streets around the square are closed to traffic. The [morning/evening] market has been held in the town square for nearly [twenty/thirty] years. Visitors can buy fresh fruit, vegetables and bread from local producers. During the [summer/winter] months, musicians perform beside the fountain and families often stay for a [picnic/concert] in the nearby park.
We have some good news for people who live in the area. The new sports centre will open its doors to the public next [Monday/Friday]. For the first week, visitors can use the swimming pool and fitness room free of [charge/cost]. Staff will also be available to answer questions about [monthly/weekly] memberships and explain how to book a place in a group class.
""","""
Visitors arriving in the city have several ways to reach their next destination. The train to the [airport/stadium] runs every fifteen minutes during the day. Passengers can buy tickets from the machines near the main [entrance/exit] or pay with a bank card at the gate. The journey takes just over [thirty/forty] minutes, including a short stop at the central station.
There are plenty of opportunities to help protect the local environment. Our team of volunteers meets on the [first/last] Saturday of every month to clean the beach. We provide gloves and [bags/boots], but we ask everyone to bring their own drinking water. At the end of the morning, we weigh the rubbish and record the [results/reasons] on our website.
"""):
        a=re.sub(r'\[(\w+)/(\w+)\]',r'\1',row);b=re.sub(r'\[(\w+)/(\w+)\]',r'\2',row)
        add('hi',audio=a,text=b,answer=[i for i,(x,y) in enumerate(zip(a.split(),b.split())) if x!=y])
    for s in choose("""
The library will close early on Friday afternoon.
All employees must attend the safety training session.
Please check the address before sending your application.
There are several ways to improve your listening skills.
""","""
The next meeting will take place in the main hall.
Fresh vegetables are available at the weekly market.
Please keep your ticket until the end of the journey.
Students can borrow equipment from the front desk.
"""):add('wd',audio=s,answer=s)
FORMS={}
for f in range(1,31):
    start=len(BANK)
    build(f)
    FORMS[f]=tuple(list(BANK)[start:])

import writing_sets
WRITING=writing_sets.build(BANK,TYPES,LENGTHS)
import drills
EXTRA=drills.build(BANK,TYPES,SPEECH,LENGTHS)
EXTRA[1]=WRITING
