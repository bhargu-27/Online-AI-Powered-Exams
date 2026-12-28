"""Stable, template-based forms. Preserve the ordering and wording for saved attempts."""
import random
import re
from types import SimpleNamespace
from mock_topics import ROWS, MAIL, SHORT

FIELDS = 'topic place tool task issue action result people activity answer clue'.split()
TOPICS = [SimpleNamespace(**dict(zip(FIELDS,row.split('|')))) for row in ROWS]
DAYS = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()
NAMES = 'Avery Morgan Jordan Alex Sam Lee Riley Charlie Taylor Robin Jamie Casey Drew Skyler'.split()
TOWNS = 'Maplefield Cedarbrook Lakeside Elmwood Northgate Riverbend Meadowvale Kingsport Pinehill Millhaven Southbank Eastwood Brookdale Westhaven Fairview Bayview Hillside Woodbridge Clearwater Newmarket Rosewood Seaview Oakridge Greenfield Redbridge Hillcrest Lakeview Silverton'.split()

def cap(s):
    return s[0].upper()+s[1:]

def build_extra(form,add):
    i=form-3
    rng=random.Random(76300+i)
    def topic(offset):
        return TOPICS[(i+offset)%28]
    def article(noun):
        return 'an' if noun[0] in 'aeiou' else 'a'
    def day(n):
        return DAYS[(i+n)%7]
    def town(n):
        return TOWNS[(i*3+n)%28]
    def name(n):
        return NAMES[(i+n)%14]
    def shuffle(values):
        # Fixed Fisher-Yates shuffle independent of the platform's hash order.
        seq=list(values)
        for end in range(len(seq)-1,0,-1):
            j=int(rng.random()*(end+1))
            seq[end],seq[j]=seq[j],seq[end]
        return seq
    def pick(t,passage,ask,correct,wrong):
        options=shuffle(correct+wrong)
        add(t,ask=ask,options=options,answer=[n for n,x in enumerate(options) if x in correct],
            **{'audio' if t in ('lc','lm','mw') else 'text':passage})
    def gaps(t,passage):
        if t=='rw' and i%4!=0 and any(z in passage for z in ('[completing','[majority','[discourage')):
            base=re.findall(r'\[(.*?)\]',passage)
            for slot in shuffle(base)[:2]:
                passage=passage.replace('['+slot+']',slot.split('/')[0])
            extra={
                'began':'begin/begun/beginning','working':'worked/works/work',
                'provided':'providing/provides/provide','practical':'practically/practice/practices','skills':'skilled/skilfully/skilling',
                'earning':'earn/earned/earns','applying':'apply/applied/applies','position':'positions/positioned/positioning',
                'survey':'surveys/surveyed/surveying','preferred':'preferring/prefers/preference','morning':'mornings/yesterday/tomorrow',
                'attendance':'attend/attending/attends','fell':'fall/falling/fallen','decided':'deciding/decide/decides',
                'its':'it/theirs/itself','evidence':'evident/evidently/evidenced','enough':'many/several/every',
                'equipment':'equip/equipped/equipping','taking':'takes/taken/take','address':'addresses/addressed/addressing',
                'lends':'lending/lend/lender','first':'once/firstly/one'}
            extra['weeks']='week/weekly/weekend'
            matches=[m for m in re.finditer(r'\b[a-z]+\b',passage) if m[0] in extra and passage[:m.start()].count('[')==passage[:m.start()].count(']')]
            for m in sorted(shuffle(matches)[:2],key=lambda m:m.start(),reverse=True):
                passage=passage[:m.start()]+'['+m[0]+'/'+extra[m[0]]+']'+passage[m.end():]
        if t in ('rb','lb'):
            # Rotate target words across forms, including longer spelling targets.
            plain=passage.replace('[','').replace(']','')
            candidates=list(re.finditer(r'\b[a-z]{5,}\b',plain))
            selected=[]
            for m in shuffle(candidates):
                if (m.group() not in ('these','their','there','those','while','which','would','could','about','before','after','under','where','other','until','every','should','please','first','three','price','never','programme','colour','centre','practise','labelled','neighbourhood','organizers')
                        and m.group() not in [a.group() for a in selected]
                        and all(abs(m.start()-a.start())>12 for a in selected)):
                    selected.append(m)
                if len(selected)==4:break
            if len(selected)==4:
                passage=plain
                for m in sorted(selected,key=lambda x:x.start(),reverse=True):
                    passage=passage[:m.start()]+'['+m.group()+']'+passage[m.end():]
        slots=[s.split('/') for s in re.findall(r'\[(.*?)\]',passage)]
        answer=[s[0] for s in slots]
        text=re.sub(r'\[.*?\]','___',passage)
        if t=='lb':
            add(t,text=text,answer=answer,audio=re.sub(r'\[(.*?)\]',r'\1',passage))
        else:
            options=[shuffle(s) for s in slots] if t=='rw' else shuffle(answer+shuffle(['unlikely','narrowly','previously','gradually','elsewhere','recently','unexpectedly','rarely','nearly','closely'])[:2])
            add(t,text=text,answer=answer,options=options)
    def order(*parts):
        options=shuffle(parts)
        if list(parts)==options:options=options[1:]+options[:1]
        add('ro',options=options,answer=[options.index(p) for p in parts])

    x,y,z,u,v,w=map(topic,[1,6,11,16,21,26])
    for text in [
        f'When {x.issue}, the people running the {x.place} decided to try something different. After several weeks of discussion, {x.action}. The change was small, yet {x.result}.',
        f'What does a typical day at {article(y.place)} {y.place} look like? A new series of photographs explores that question. Each picture captures a different moment, from the early preparations to the point when the last person turns off the lights.',
        f'Learning about {z.topic} can be difficult without a chance to practise. In {town(2)}, local {z.people} have started offering short lessons for adults who want to try {z.activity} before committing to a full course.',
        f'A century ago, the site of the {u.place} was covered by trees. Only one of those trees survives today. Its wide branches stretch across the entrance, providing shade for visitors who gather there on warm afternoons.',
        f'Visitors to the {v.place} often ask about the {v.tool} in the glass case. It belonged to one of the founders, whose family donated it along with several photographs and a handwritten account of the early years.',
        f'Every spring, {town(5)} holds a festival celebrating {w.topic}. Although the programme includes competitions, the most popular event is a conversation with experienced {w.people}. Audience members are invited to ask questions about their first attempts and the mistakes they made.']:
        add('ra',text=text,ref=text)

    a,b,c,d,e,f,g,h,j,k,m=[topic(n) for n in (4,9,14,19,24,2,7,12,17,22,27)]
    sentences=[
        f'The {a.place} will be closed for repairs until {day(1)}.',
        f'Have you ever tried {b.activity} without any help?',
        f'Before we {c.task}, please check the equipment.',
        f'Our guest speaker will discuss the history of {d.topic} in {town(4)}.',
        f'A group of {e.people} offered to help with the fundraiser.',
        f'Could you put the {f.tool} back where you found it?',
        f'Anyone interested in {g.topic} should contact the course coordinator by noon.',
        f'We watched the {h.people} as they prepared for another busy day.',
        f'According to the guide, {j.action}.',
        f'The instructions for {k.activity} are on the back of the card.',
        f'I was surprised to learn that {m.result}.']
    alternatives=[
        f'Are you still planning to visit the {a.place} on {day(5)}?',
        f'{cap(b.activity)} is often more difficult than it looks.',
        f'The instructor would like us to {c.task} independently.',
        f'The introduction to {d.topic} has been translated into several languages.',
        f'How many {e.people} will attend the conference next month?',
        f'Please remember to clean the {f.tool} after use.',
        f'The exhibition on {g.topic} attracted hundreds of local families.',
        f'Neither of the two {h.people} had visited {town(2)} before.',
        f'Could you explain why {j.action}?',
        f'We spent most of the morning {k.activity}.',
        f'Following the latest improvements, {m.result}.']
    for index,sentence in enumerate(sentences):
        if (form*7+index*3)%13<6:sentence=alternatives[index]
        add('rs',audio=sentence,ref=sentence)

    for n,(unit,labels,title) in enumerate([
        ('Visitors',['January','March','May','July','September'],f'Visits to the {topic(4).place}'),
        ('Dollars',['Equipment','Travel','Training','Rent','Insurance'],f'Monthly expenses for the {topic(8).topic} club'),
        ('Participants',[town(1),town(2),town(3),town(4),town(5)],f'Attendance at introductory sessions on {topic(18).topic}')]):
        values=shuffle([12+int(rng.random()*9)+idx*13+3*i for idx in range(5)])
        chart=dict(name=title,unit=unit,labels=labels,values=values)
        high,low=values.index(max(values)),values.index(min(values))
        add('di',chart=chart,ref=f'{title}. The highest figure is for {labels[high]} at {values[high]} and the lowest is for {labels[low]} at {values[low]}. The difference is {max(values)-min(values)} {unit.lower()}.')

    a,b,c=topic(10),topic(15),topic(20)
    scenarios=[
        (f'Your friend invited you to {article(a.topic)} {a.topic} lesson on {day(2)}, but you have a job interview at the same time. Speak to your friend, explain the conflict and suggest another way to spend time together.',
         f'Thanks for inviting me to the {a.topic} lesson. I have an interview that day and I cannot move it. Would you like to meet for lunch on {day(3)} instead?'),
        (f'You are leading a group visit to the {b.place}. The bus has broken down and your group will be forty minutes late. Call the person in charge and ask how to adjust the visit.',
         f'Hello, I am calling about our visit to the {b.place}. Our bus has broken down and we will arrive about forty minutes late. Could we join the next tour or have a shorter visit?'),
        (f'You borrowed {article(c.tool)} {c.tool} from a colleague and accidentally damaged it. Talk to your colleague about what happened. Apologize and offer a solution.',
         f'I am really sorry about the {c.tool} you lent me. I dropped it while carrying it home and damaged it. I will pay for a repair or buy a replacement. Which would you prefer?')]
    issue,recipient,request,event,guest,helping=MAIL[(i+9)%28].split('|')
    choices=[
        (f'You have been asked to speak at {event}. You can only stay for the first hour. Call the organizer and explain what time you can come and how you could contribute.',
         f'Thank you for including me. I can come at nine, but I need to leave by ten for work. Could I say a few words at the beginning and answer questions before I leave?'),
        (f'You are calling {recipient} about {issue}. Explain how this affects you, ask for help and request a response by {day(1)}.',
         f'Hello, I am calling about {issue}. I have already had to change my plans twice. Could you please {request} and let me know by {day(1)}?'),
        (f'Your friend wants to learn about {c.topic}. Recommend a visit to the {c.place}, explain what your friend could learn and offer to go along.',
         f'I remember you wanted to try {c.topic}. Why not come to the {c.place} with me? We could watch the {c.people} and ask them about {c.activity}. Would you be free this weekend?'),
        (f'A new colleague is nervous about {b.activity}. Reassure your colleague, recommend a first step and offer support.',
         f'It is natural to be nervous about {b.activity} at first. Let us watch an experienced colleague and then try it together. I can stay with you until you feel comfortable.'),
        (f'You are planning {event}. Speak directly to {guest}, explain the purpose and ask for a specific contribution.',
         f'We are planning {event} to bring neighbours together. Could you {helping}? Your help would make it much easier for us to welcome everyone. Could we discuss the details tomorrow?'),
        (f'Your local {a.place} plans to close on weekends. Speak to the manager, explain why weekend access matters and suggest a compromise.',
         f'I understand the need to reduce costs, but many of us work during the week. Could you keep the {a.place} open on Saturday mornings and close earlier on a weekday instead?')]
    for j,(situation,sample) in enumerate(scenarios):
        variant=(i+j)%3
        if variant: situation,sample=choices[j+3*(variant-1)]
        add('rt',text=situation,audio=situation,ref=sample)

    a=topic(10)
    add('as',audio=f'Who or what {a.clue}?',ref=cap(a.answer)+'.')
    for pair in SHORT[i].split(';'):
        question,answer=pair.split('|')
        add('as',audio=question,ref=answer+'.')

    a=topic(0)
    text=(f'The {a.place} in {town(0)} has been operating for more than a decade. Until recently, {a.issue}. People working there had raised the matter at several meetings, but there was little agreement about what to do. Some members wanted to spend money on a major renovation. Others felt that a simpler change was worth trying first.\n\n'
          f'After a month of observation, {a.action}. The change was tested for six weeks. During that period, {a.result}. A follow-up survey showed that the majority of those involved wanted to keep the new arrangement. Several respondents also suggested sharing the findings with similar organizations nearby.\n\n'
          f'The team has agreed to continue the experiment through the winter. Before making a permanent decision, it will compare the results with figures from the same months last year to see whether seasonal changes influenced the outcome.')
    conclusion='The team will check for seasonal effects before deciding whether to continue.'
    if i%3==1:
        text=(f'What can one organization learn from another? A regional network of {a.people} recently held its first meeting in {town(0)}. Rather than inviting formal presentations, the organizers asked each group to bring an example of a problem it had solved. The team from the local {a.place} described how {a.issue}.\n\n'
              f'After two unsuccessful attempts to resolve the issue, {a.action}. Within weeks, {a.result}. The team emphasized that the same approach might need adjusting elsewhere, particularly in places with fewer resources.\n\n'
              'Several participants asked for details of the trial. As a result, the network has decided to publish a monthly newsletter describing practical solutions, including the costs and difficulties involved. Members will be invited to write about failures as well as successes.')
        conclusion='A regional newsletter will share this experience and other practical lessons.'
    elif i%3==2:
        text=(f'When a student journalist visited the {a.place} in {town(0)}, she expected to write about the daily routines of local {a.people}. Instead, a conversation with a long-serving employee led her to investigate why {a.issue}. Staff members had noticed the problem, but each assumed someone else had already reported it.\n\n'
              f'The journalist collected observations from staff on different shifts and sent a short report to the manager. The following week, {a.action}. By the end of the month, {a.result}.\n\n'
              'The manager has now introduced an anonymous suggestion box and promised to discuss new concerns at every staff meeting. The journalist believes that the willingness to listen to employees was more important than the publicity her article eventually received.')
        conclusion='Management will gather anonymous staff suggestions to identify problems earlier.'
    add('sw',text=text,ref=f'At the {a.place}, {a.issue}. In response, {a.action}. Following the trial, {a.result}. {conclusion}')

    issue,recipient,request,event,guest,helping=MAIL[i].split('|')
    add('em',text=f'You recently experienced {issue}. Write an email to {recipient}.',
        goals=['Explain what happened and when.','Describe the impact on your plans.',f'Ask the recipient to {request} and specify a deadline.'],
        ref=f'Dear Sir or Madam,\n\nI am writing about {issue}. I first noticed the problem last {day(1)} and called your office that afternoon. Although a member of staff took my details, I have yet to receive an update.\n\nI have had to rearrange two appointments to deal with this matter. Could you please {request} by the end of this week? I can provide the original correspondence if that would help.\n\nThank you for your assistance. I look forward to your reply.\n\nKind regards,\n{name(3)}')
    add('em',text=f'You are organizing {event} in {town(4)}. Write to {guest} to ask for support.',
        goals=['Introduce the event and its purpose.',f'Explain why you would like the recipient to {helping}.','Propose a time to discuss practical details.'],
        ref=f'Dear Sir or Madam,\n\nI am helping to organize {event} in {town(4)} next month. Our aim is to bring people together and give new members of the community a chance to make connections.\n\nWould you be willing to {helping}? Your support would allow our small team to focus on welcoming the guests and keeping the event affordable.\n\nCould we arrange a phone call on {day(2)} afternoon to discuss the details? I would be happy to work around your schedule.\n\nBest regards,\n{name(6)}')

    a,b,c,d,e=map(topic,[2,7,12,17,22])
    # Draw the first two dropdown exercises from independent local case notes.
    def case_gaps(x,context):
        story=f'{context} {cap(x.issue)}. To deal with this problem, {x.action}. As a result, {x.result}.'
        terms=list(re.finditer(r'\b[a-z]{4,}\b',story))
        selected=[]
        for m in shuffle(terms):
            if m.group() in ('that','they','with','this','from','were','than','more','each','when','less','some','into','could','their','many','have','what','over','these','first','before','there','about','after','until','last','once','most','also'):continue
            if any(abs(m.start()-a.start())<18 or a.group()==m.group() for a in selected):continue
            selected.append(m)
            if len(selected)==4:break
        assert len(selected)==4
        for m in sorted(selected,key=lambda x:x.start(),reverse=True):
            distractors=shuffle([w for w in ('departure','refused','tolerate','closely','ancient','approved','silently','opposite','distant','frozen','investigate','instead','temporary','adjustment','supply','matters','explore','rainfall','illness','journey','closure','pilots') if w not in story])[:3]
            story=story[:m.start()]+'['+'/'.join([m.group()]+distractors)+']'+story[m.end():]
        gaps('rw',story)

    case_gaps(a,f'The {a.place} in {town(1)} recently reviewed its operating procedures.')
    case_gaps(b,f'Last year, a group of {b.people} noticed a difficulty that affected their daily routine.')
    gaps('rw',f'After [completing/complete/completion/completes] a course in {c.topic}, {name(2)} began working at {article(c.place)} {c.place}. The position provided an [opportunity/opportune/opportunities/fortunately] to develop practical skills [while/despite/during/unless] earning a salary. The experience proved [valuable/value/valuably/values] when applying for a permanent role.')
    gaps('rw',f'A survey of {d.people} found that the [majority/major/mostly/majorly] preferred morning sessions. [Although/Despite/During/Unless] attendance fell in winter, the club decided to [maintain/maintenance/maintained/maintaining] its schedule until enough evidence had been [collected/collection/collect/collecting].')
    gaps('rw',f'The cost of equipment can [discourage/discouraging/discouragement/discouraged] beginners from taking up {e.topic}. To address this [issue/issues/issued/issuing], the {e.place} lends equipment free of [charge/charged/charging/charges] for the first three weeks of each [course/courses/teach/learn].')

    a,b=topic(3),topic(9)
    def facts(t,intro,pairs):
        # Choose a different policy mix and a different pair of supported claims.
        statements=[]
        claims=[]
        for sentence,positive,negative in pairs:
            yes=bool(int(rng.random()*2))
            statements.append(sentence[0 if yes else 1])
            claims.append((positive,negative) if yes else (negative,positive))
        keys=shuffle(range(len(pairs)))[:2]
        pick(t,intro+' '+' '.join(statements),'Which two statements does the speaker confirm?' if t=='lm' else 'Which two statements are supported by the notice?',
             [claims[j][0] for j in keys],[pair[1] for j,pair in enumerate(claims) if j not in keys])

    facts('rm',f'The {a.place} in {town(3)} will hold an open day on {day(1)}.',[
        (('Admission is free for everyone.','Only children can enter without paying.'),'Adults can enter free of charge.','Adults need to pay an admission fee.'),
        (('Reserve demonstrations in advance.','Demonstrations cannot be reserved ahead of time.'),'Advance reservations are necessary for demonstrations.','Demonstrations are available without booking.'),
        (('Children must stay with an adult.','Children may explore on their own.'),'Children need to be accompanied.','Children can explore independently.'),
        (('Our café will serve lunch throughout the event.','The café is closed for repairs.'),'Visitors can purchase lunch at the café.','The café will be closed.'),
        (('No photographs are allowed indoors.','Guests may take pictures inside the venue.'),'Indoor photography is prohibited.','Guests can take photos inside.')])
    facts('rm',f'The {b.topic} association has announced arrangements for its annual meeting in {town(6)}.',[
        (('The committee will repay half of each train fare.','The association cannot cover any travel costs.'),'Some train expenses can be claimed.','Members pay the full cost of travel.'),
        (('Online participants may vote.','Only members in the room may vote.'),'Remote participants have voting rights.','Voting requires physical attendance.'),
        (('A recording will be shared afterwards.','The meeting will not be recorded.'),'Members can access a recording later.','There will be no recording.'),
        (('Annual fees are due before the meeting.','Annual fees are payable only after the event.'),'Fees must be paid in advance.','Fees are due after the meeting.'),
        (('We have reserved rooms at a nearby hotel.','Members must find their own accommodation.'),'The association has made hotel reservations.','Members must arrange their own lodging.')])
    a,b=topic(8),topic(14)
    order(f'The {a.place} asked its regular visitors to complete a survey.', 'One question on that survey concerned weekend opening hours.', 'Most respondents to that question wanted an earlier start on Saturdays.', 'In response to this preference, the doors now open at eight on Saturday mornings.')
    order(f'A group of {b.people} decided to document the history of {b.topic} in {town(0)}.', 'Their first step was to interview the oldest members of the group.', 'Those interviews produced several hours of recordings.', 'Once edited, the recordings became the basis of a weekly radio series.')

    a,b,c,d=map(topic,[4,11,18,25])
    gaps('rb',f'At the {a.place}, {a.issue}. After considering several options, {a.action}. The change proved worthwhile because {a.result}.')
    gaps('rb',f'The annual {b.topic} festival attracts a large [crowd] each year. To [reduce] congestion, organizers have arranged a [shuttle] service linking the station with the main [entrance].')
    gaps('rb',f'Experienced {c.people} often keep a [record] of their progress. Looking back at earlier [entries] helps them [identify] areas for improvement and set realistic [goals] for the future.')
    gaps('rb',f'The {d.place} relies on [donations] from local businesses. These funds [cover] the cost of repairs and allow the team to offer [free] lessons to children from low income [families].')
    a,b=topic(13),topic(23)
    pick('rc',f'Looking back at the changes at the {a.place}, staff identified one decision that made a real difference. They recalled that {a.issue}. After a short investigation, {a.action}. Although a full review is still months away, {a.result}.',
         'What was the reported outcome of the change?',[cap(a.result)+'.'],[cap(topic(j).result)+'.' for j in (0,4,7)])
    pick('rc',f'The first {b.topic} course in {town(2)} filled up in a single afternoon. A second course attracted just four people. The organizer later discovered that the second course had been advertised only through a private mailing list, whereas the first had appeared in the local paper and on public notice boards.',
         'What is the most likely explanation for the difference in enrolment?',['Fewer people heard about the second course.'],['The first course was cheaper.','The instructor had changed.','The town had stopped printing newspapers.'])

    a=topic(25)
    add('ss',audio=f'Last year we started a project at the {a.place} in {town(2)}. Our main concern was that {a.issue}. We had a number of suggestions, including a few that would have cost more than our entire annual budget. In the end, {a.action}. We decided to give it a month before asking everyone what they thought. The results came as a pleasant surprise. For one thing, {a.result}. We also heard from people who had been doubtful at first but now wanted the change to stay. We plan to continue for another year and share our findings at a regional meeting next spring.',
        ref=f'At the {a.place}, {a.action}. Afterwards, {a.result}. The project will continue next year.')
    a,b=topic(5),topic(19)
    facts('lm',f'Thank you for joining our introduction to {a.topic}. We meet at the {a.place} on {day(4)} morning. Before we start, let me go over a few arrangements for the day.',[
        (('You can arrive ten minutes early to meet the team.','We cannot let anyone in before the stated start time.'),'Early entry is possible.','Early arrivals must wait outside.'),
        ((f'We provide everything you need for {a.activity}.','You will need to bring your own equipment.'),'Equipment is supplied.','Participants must bring their own equipment.'),
        (('Bring your own lunch as the café will be closed.','We will serve a free meal at midday.'),'Participants need a packed lunch.','Lunch will be provided.'),
        (('Everyone will work with a partner.','You will work individually throughout the session.'),'The work will be done in pairs.','Participants will work alone.'),
        (('You can leave your belongings in a locker.','Unfortunately, our lockers are out of service.'),'Lockers are available.','The lockers cannot be used.')])
    facts('lm',f'Our club for local {b.people} has just moved to a new building in {town(6)}. A few people have asked about the new arrangements, so here is a quick update.',[
        ((f'We are keeping our usual meeting time on {day(2)} evenings.',f'Our meetings are moving from {day(2)} mornings to {day(3)} evenings.'),'The meeting schedule remains unchanged.','The club will meet on a different day.'),
        (('The main entrance faces the river.','The main entrance faces the road opposite the river.'),'The entrance overlooks the water.','The entrance faces the road.'),
        (('A covered bicycle rack is beside the side gate.','Our only bike rack is out in the open without a roof.'),'Bicycles can be left under cover.','There is no sheltered bicycle parking.'),
        (('Drivers can park across the road for a small fee.','Drivers can use the opposite car park free of charge.'),'Drivers need to pay to park.','Car parking is free.'),
        (('A local company will cover our entire rent.','The members will cover the rent without any outside support.'),'A business is paying the rent.','Members are funding the rent themselves.')])
    a,b,c=topic(6),topic(16),topic(26)
    gaps('lb',f'At our last meeting in {town(6)}, several people asked what was happening at the {a.place}. You may remember that {a.issue}. After talking to everyone involved, {a.action}. We have been watching the situation closely since then. I am pleased to report that {a.result}. We will discuss the next steps in September.')
    gaps('lb',f'A group of {b.people} recently visited a local school to talk about their [experience]. They brought several pieces of [equipment] and showed students how to use them. After the [demonstration], the students had an opportunity to ask questions about {b.activity} and the importance of [regular] practice.')
    gaps('lb',f'Our trip to the {c.place} has been moved to {day(3)} because of [unexpected] repairs. The bus will leave from the usual [location] at nine in the morning. Please keep your original ticket as it will remain [valid] for the new date. Anyone unable to attend can request a full [refund].')
    a,b=topic(1),topic(15)
    pick('lc',f'When I started helping out at the {a.place}, {a.issue}. People were beginning to complain, and several of us thought we would need outside help. Then {a.action}. I was doubtful at first, but {a.result}. I am glad now that we gave it a try.',
         'Which change does the speaker describe?',[cap(a.action)+'.'],[cap(topic(j).action)+'.' for j in (11,20,27)])
    delay,reason=shuffle([
        ('the construction noise made it impossible to hear anyone','Noise from nearby building work.'),
        ('the camera stopped working just before the first interview','A camera malfunction.'),
        ('the crew missed the train and arrived after everyone had left','The film crew arrived too late.'),
        ('our permit had expired and we could not enter the building','The lack of a valid permit.')])[0]
    pick('lc',f'We planned to film the {b.people} on {day(1)} at the {b.place}. We had set aside the entire morning and prepared a list of questions. Unfortunately, {delay}. We have arranged to return next week, and I hope we will have better luck then.',
         'What prevented the team from completing the interviews?',[reason],[x for x in ['Noise from nearby building work.','A camera malfunction.','The film crew arrived too late.','The lack of a valid permit.'] if x!=reason])
    a,b=topic(7),topic(17)
    for x,lead in [(a,'At our annual meeting, we heard from a group of local'),
                   (b,'Last month I interviewed some experienced')]:
        ending,last=x.result.rsplit(' ',1)
        pick('mw',f'{lead} {x.people}. They told us that {x.issue}. That explains why {x.action}. The decision was a success because {ending}',
             'Which word completes the recording?',[last],shuffle([s for s in ('supplies','sooner','repairs','office','rehearsal','abroad','carpets','rent','winter','telephone','building','weather','direction') if s!=last])[:3])
    a,b=topic(8),topic(18)
    for passage in [
        f'The {a.place} will host a [special/private] event for [local/visiting] families next {day(2)}. Visitors will have the chance to watch experienced {a.people} at work and ask questions about their [methods/materials]. The event begins at ten and ends at [four/five]. Tickets are available from the [office/station] near the entrance.',
        f'A new [training/walking] programme for {b.people} will begin in {town(5)} next [month/week]. Each session will include a short [discussion/presentation] followed by practical exercises. The organizers hope to attract people with [different/similar] levels of experience. There is no [charge/limit] for the first session.']:
        extra={'event':'meeting','visitors':'students','people':'adults','ten':'nine','tickets':'passes','entrance':'exit','programme':'course','session':'lesson','practical':'written','exercises':'assignments','organizers':'instructors','experience':'ability','chance':'opportunity','ask':'answer','questions':'concerns','each':'every','new':'short','first':'last','short':'long'}
        possible=list(re.finditer(r'\[(\w+)/(\w+)\]|\b(?:'+'|'.join(extra)+r')\b',passage,flags=re.I))
        targets=shuffle(possible)[:5]
        for m in reversed(possible):
            orig=m[1] or m[0]
            alt=m[2] or extra[orig.lower()]
            word='['+orig+'/'+(cap(alt) if orig.istitle() else alt)+']' if m in targets else orig
            passage=passage[:m.start()]+word+passage[m.end():]
        audio=re.sub(r'\[(\w+)/(\w+)\]',r'\1',passage)
        text=re.sub(r'\[(\w+)/(\w+)\]',r'\2',passage)
        add('hi',audio=audio,text=text,answer=[j for j,(s,t) in enumerate(zip(audio.split(),text.split())) if s!=t])
    if i%2:
        lines=[f'Our tour of the {topic(3).place} has been postponed.',
               f'The college offers evening classes in {topic(21).topic}.',
               f'New {topic(11).people} must register at the main office.',
               f'The guide explained the importance of {topic(15).activity}.']
    else:
        lines=[f'The {topic(13).place} requires advance notice for group visits.',
              f'Several {topic(24).people} have applied for the new position.',
              f'Our next discussion will focus on {topic(3).activity}.',
              f'Please return the {topic(11).tool} before the afternoon session begins.']
    for s in lines:
        add('wd',audio=s,answer=s)
