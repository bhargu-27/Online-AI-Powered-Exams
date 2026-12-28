"""Independent speaking, reading and listening practice. Keep row IDs stable."""
import random
import re

# venue | activity | materials | problem | remedy | result | short question | answer | dictation
DATA="""aquarium|feeding demonstrations|fish tanks|children could not see over the rail|installed a raised viewing platform|younger visitors had a better view|What do fish use to breathe underwater?|Gills|The aquarium closes for maintenance every second Tuesday.
courthouse|public hearings|case files|visitors entered the wrong hearing rooms|put electronic schedules at the entrance|fewer hearings started late|What do we call a group of people who decide a verdict in court?|A jury|All electronic devices must remain silent during the hearing.
fruit market|cooking displays|fresh peaches|shoppers could not tell which fruit was locally grown|introduced labels showing the farm of origin|sales of local fruit increased|What is the hard centre of a peach called?|A pit or stone|Seasonal produce is available from the stalls near the bridge.
planetarium|evening shows|star maps|school groups arrived after the show had started|offered a later screening for schools|more classes attended the entire show|Which planet is famous for its bright rings?|Saturn|Please allow your eyes to adjust to the darkness.
animal shelter|adoption days|pet carriers|visitors chose pets without understanding their needs|arranged short meetings with animal carers|fewer animals were returned|What is a young cat called?|A kitten|New owners receive written instructions about feeding their pets.
railway depot|heritage tours|vintage engines|tours regularly ran beyond the advertised time|divided the route into shorter sections|guides finished on schedule|What do we call the tracks on which trains run?|Rails|The original engines were restored by retired railway workers.
botanical garden|guided walks|rare plants|visitors struggled to identify unfamiliar species|added illustrated signs along the paths|more visitors completed the self-guided route|Which part of a plant usually absorbs sunlight?|Leaves|The tropical collection requires careful control of humidity.
community radio station|live interviews|headphones|listeners missed interviews broadcast during work hours|published recordings each evening|the audience grew beyond the local area|What is a person who presents a radio programme called?|A host or presenter|The interview will be broadcast immediately after the local news.
recycling depot|collection days|plastic containers|households mixed different kinds of waste|displayed photographs above each bin|staff spent less time sorting materials|What material is made by recycling old newspapers?|Paper|Separate the cardboard from the glass before leaving home.
chocolate factory|tasting sessions|cocoa beans|large groups made the tasting room uncomfortable|introduced smaller groups at regular intervals|visitors spent longer asking questions|Which taste is the opposite of sweet in dark chocolate?|Bitter|The company purchases cocoa directly from small farming communities.
language centre|conversation groups|picture cards|beginners rarely joined group discussions|paired learners for short conversations|more students contributed during class|What do you call a word with a similar meaning to another word?|A synonym|Participants are encouraged to practise unfamiliar expressions at home.
wildlife reserve|bird walks|binoculars|large groups disturbed nesting birds|introduced a limit on group size|guides observed more species on each walk|What do birds build to hold their eggs?|A nest|Visitors should remain on the marked path throughout the reserve.
farmers market|produce sales|wooden crates|vendors regularly discarded unsold vegetables|arranged an evening collection for a local kitchen|less food ended up in landfill|Which vegetable is commonly used to make French fries?|A potato|Volunteers collect unsold vegetables at the end of the afternoon.
postal depot|parcel collections|shipping labels|recipients could not visit during office hours|extended collection hours on Thursdays|the number of unclaimed parcels declined|What do you stick on an envelope to pay for delivery?|A stamp|The sender must include a complete return address.
community college|career workshops|application forms|graduates found it difficult to describe their experience|offered individual practice interviews|students felt better prepared for job applications|What is the document listing your employment history called?|A resume or CV|Several employers have confirmed their attendance at the careers fair.
mineral museum|geology talks|rock samples|visitors confused similar minerals|provided samples that visitors could handle|students identified more minerals correctly|What is a person who digs for coal called?|A miner|The collection includes several unusual examples of volcanic rock.
public greenhouse|seed exchanges|seed packets|residents planted seeds at the wrong time|printed planting dates on each packet|more seedlings survived the spring|What is the process of a seed starting to grow called?|Germination|These seeds require plenty of moisture during the first week.
bus terminal|passenger transfers|route maps|travellers missed connections between platforms|placed departure screens beside arriving buses|more people caught their connecting service|What is a person travelling on a bus called?|A passenger|Passengers transferring downtown should keep their original tickets.
waterfront park|outdoor screenings|folding chairs|wind made it difficult to hear the dialogue|offered portable receivers to viewers|people at the back could follow the film|What is the written translation displayed during a film called?|Subtitles|The final screening depends on suitable weather conditions.
music school|student recitals|string instruments|students felt nervous performing for strangers|scheduled informal rehearsals for families|more students volunteered for solo performances|How many strings does a standard violin have?|Four|The rehearsal space is reserved for students until midday.
community bakery|bread workshops|mixing bowls|students struggled to follow written instructions|filmed each step of the process|participants made fewer mistakes at home|What ingredient makes bread rise through fermentation?|Yeast|Allow the dough to rest before shaping each loaf.
maritime centre|navigation lessons|nautical charts|students found distances on maps confusing|introduced practical exercises along the shore|learners estimated distances more accurately|What is the left side of a ship called when facing forward?|Port|The harbour entrance is clearly marked on this chart.
city archive|history sessions|old letters|researchers spent hours searching unlabelled folders|organized records by date and family name|visitors located documents more quickly|What is a written account of your own life called?|An autobiography|The original documents must be handled with considerable care.
community pool|fitness sessions|foam floats|beginners felt uncomfortable in deep water|moved introductory classes to the shallow end|more adults completed the course|Which stroke involves swimming on your back?|Backstroke|The evening session includes a short period of independent practice.
medical centre|health workshops|information leaflets|visitors struggled with unfamiliar terminology|rewrote the instructions in everyday language|participants asked more detailed questions|What is the name of the document a doctor writes to order medicine?|A prescription|The reception desk is located opposite the main staircase.
winter festival site|ice displays|carving tools|large crowds blocked the main path|created a separate exit near the river|people moved through the displays more easily|At what temperature does pure water freeze in degrees Celsius?|Zero|The sculptures are illuminated shortly after sunset each evening.
design centre|product exhibitions|fabric samples|visitors could not compare different materials|placed samples together on a central table|buyers made decisions more quickly|What tool measures the length of a piece of fabric?|A tape measure|Please indicate your preferred colour on the order form.
train station|commuter services|ticket machines|long queues formed at the ticket counter|assigned assistants to help people use the machines|waiting times fell during rush hour|What do we call the journey from home to work?|A commute|The express service stops at only three stations.
community orchard|harvest weekends|fruit baskets|volunteers picked fruit before it was ripe|marked suitable trees with coloured ribbons|the quality of the harvest improved|What do we call land where fruit trees are grown?|An orchard|The newly planted trees will produce fruit in several years.
visitor centre|walking tours|street maps|tourists often arrived without suitable footwear|added a packing list to booking confirmations|fewer visitors had to leave the tour early|What is the person who leads a sightseeing tour called?|A guide|The walking route includes a steep section near the entrance.""".splitlines()

def build(bank,types,speech,lengths):
    groups={0:{},2:{},3:{}}
    for n,row in enumerate(DATA,1):
        site,event,items,problem,action,result,question,answer,dictation=row.split('|')
        rng=random.Random(1900+n)
        def mix(values):
            return sorted(values,key=lambda _:rng.random())
        def add(t,**fields):
            skill,title,guide=types[t]
            ids=groups[skill].setdefault(n,dict(title=site.title(),ids=[]))['ids']
            key=f'p{n}{t}{len(ids)+1}'
            q=dict(id=key,type=t,title=title,skill=skill,guide=guide,**fields)
            if t in speech:q.update(prep=speech[t][0],limit=speech[t][1])
            if t in lengths:q.update(low=lengths[t][0],high=lengths[t][1],seconds=lengths[t][2])
            bank[key]=q
            ids.append(key)
        def choices(t,source,ask,correct,wrong):
            options=mix(correct+wrong)
            add(t,ask=ask,options=options,answer=[i for i,x in enumerate(options) if x in correct],
                **{'audio' if t.startswith('l') or t=='mw' else 'text':source})
        def blanks(t,story):
            options=[s.split('/') for s in re.findall(r'\[(.*?)\]',story)]
            text=re.sub(r'\[.*?\]','___',story)
            keys=[x[0] for x in options]
            if t=='lb':
                add(t,text=text,audio=story.replace('[','').replace(']',''),answer=keys)
            else:
                opts=[mix(s) for s in options] if t=='rw' else mix(keys+['arrange','eventually'])
                add(t,text=text,answer=keys,options=opts)
        day='Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()[n%7]
        person='Ali Kim Pat Jean Robin Alex Taylor'.split()[n%7]
        a=f'At the {site}, {problem}. After considering several possible solutions, the team {action}. Within a few weeks, {result}. The staff now plan to publish a short report on their experience.'
        add('ra',text=a,ref=a)
        add('rs',audio=f'Please ask the team at the {site} about their plans for {day}.',ref=f'Please ask the team at the {site} about their plans for {day}.')
        alternate=DATA[(n+5)%30].split('|')[5]
        add('rs',audio=f'Nobody expected that {alternate}.',ref=f'Nobody expected that {alternate}.')
        labels=['Winter','Spring','Summer','Autumn']
        values=mix([n*2+v for v in (12,27,48,61)])
        add('di',chart=dict(name=f'Enquiries about {event}',unit='Telephone calls',labels=labels,values=values),
            ref=f'{labels[values.index(max(values))]} had the most enquiries at {max(values)}. The lowest figure was {min(values)} in {labels[values.index(min(values))].lower()}.')
        scenario,reply=[
            (f'You have been asked to help at the {site} on {day}. You have never worked there. Call the coordinator to ask about your duties and what to bring.',
             f'Hello, I am helping at the {site} on {day} for the first time. Could you tell me what I will be doing and whether I need to bring anything with me?'),
            (f'Your friend is visiting the {site} on {day}. Give directions from the bus stop, suggest a meeting time and explain how to contact you.',
             f'When you get off the bus, turn left at the lights. I can meet you outside the {site} at ten on {day}. Send me a text if you get delayed.'),
            (f'Your class plans to visit the {site}. Your teacher wants someone to organize transport. Volunteer to help and explain how you will do it.',
             f'I would be happy to arrange our trip to the {site}. I can confirm the number of passengers today, compare prices and ask you to approve the best option tomorrow.')][n%3]
        add('rt',audio=scenario,text=scenario,ref=reply)
        add('as',audio=question,ref=answer+'.')
        text=f'The {site} is preparing for a busy season. Staff have received several requests for more information about {event}.'
        banks=[
            'Anyone [wishing/wish/wishes/wished] to attend should [contact/contacting/contacts/contacted] the office [before/because/while/although] noon on '+day+'. A written [confirmation/confirm/confirmed/confirms] will follow.',
            'The new [schedule/schedules/scheduling/scheduled] is now available [on/throughout/among/between] our website. It [includes/including/include/inclusion] detailed [instructions/instruct/instructed/instructs] for first-time visitors.',
            'To [avoid/avoids/avoiding/avoided] delays, please [check/checking/checks/checked] the details of your booking [carefully/careful/care/caring] before [leaving/leave/leaves/left] home.']
        blanks('rw',text+' '+banks[n%3])
        site,event,*_=DATA[(n+13)%30].split('|')
        start,end=mix(['nine','ten','eleven'])[:2]
        fee='free' if n%2 else 'five dollars'
        location='upstairs' if n%3 else 'downstairs'
        choices('rm',f'The information desk at the {site} opens at {start} on {day}. General admission is {fee}. Printed guides are available {location}. Anyone needing help in another language should contact us at least two days before arriving.',
                'Which two details are correct?',[f'The desk opens at {start}.',f'Guides can be collected {location}.'],
                [f'The desk opens at {end}.','Language assistance requires no notice.','All visitors pay ten dollars.'])
        site,event,*_=DATA[(n+18)%30].split('|')
        parts=[f'{person} was asked to prepare a report on {event}.','The first step in preparing it was to interview three regular visitors.','All three interviewees mentioned the same difficulty.',f'To investigate that difficulty, {person} arranged a meeting with the manager.']
        opts=mix(parts)
        if opts==parts:opts.reverse()
        add('ro',options=opts,answer=[opts.index(z) for z in parts])
        site2,event2,items2,problem2,action2,result2,*_=DATA[(n+9)%30].split('|')
        notice=f'At the {site2}, {problem2}. In response, the management team {action2}. After a trial period of six weeks, {result2}.'
        available=list(dict.fromkeys(w for w in re.findall(r'\b[a-z]+\b',notice) if len(w)>=5 and w not in ('their','other','where','would','every','these','after','could','which')))
        for target in mix(available)[:4]:
            notice=re.sub(r'\b'+target+r'\b','['+target+']',notice,count=1)
        blanks('rb',notice)
        site,event,*_=DATA[(n+21)%30].split('|')
        reasons=[('the roof needs urgent repairs','Building work'),('the instructor is attending a conference','Staff availability'),('the roads will be closed for a parade','Travel restrictions'),('too few people have registered','Low demand')]
        reason,key=reasons[n%4]
        choices('rc',f'The next series of {event} has been postponed because {reason}. Existing bookings remain valid. Visitors who cannot attend on the new date may apply for a full refund by {day}.','What caused the postponement?',[key],[v for _,v in reasons if v!=key])
        site,event,items,problem,action,result,*_=DATA[(n+2)%30].split('|')
        add('ss',audio=f'You asked me what has changed at the {site}. Well, for a long time, {problem}. We talked to people who used the service regularly and asked what would make a difference to them. Their suggestions were surprisingly practical. We discussed costs at our next meeting and finally decided to go ahead. The team {action}. The change was introduced gradually over several weeks so that everyone could get used to it. By the time we collected feedback again, {result}. We will keep the new arrangement in place for another six months before we make a final decision.',
            ref=f'The {site} team {action}. Afterwards, {result}. The trial will continue for six more months.')
        site=DATA[(n+4)%30].split('|')[0]
        access='train' if n%2 else 'bus'
        other='bus' if n%2 else 'train'
        choices('lm',f'If you are coming to the {site} on {day}, I recommend taking the {access}. The main car park is being resurfaced and the road beside the entrance is very narrow. You can still come by bicycle if you wish. We have installed new bike racks next to the information board. Please bring your own lock.',
                'Which statements match the announcement?',[f'The speaker recommends the {access}.','Visitors can park bicycles.'],[f'The speaker recommends the {other}.','Locks are supplied.','The car park has just reopened.'])
        site,event,items,problem,action,result,*_=DATA[(n+6)%30].split('|')
        spelling=[w for w in re.findall('[a-z]+',problem+' '+action+' '+result) if len(w)>=6 and w not in ('coloured','centre','organized','labelled','travellers','afterwards')]
        passage=f'Our team at the {site} has been working on a new project. We noticed that {problem}. After a short discussion, we {action}. The change was introduced last month. Since then, {result}. Thank you to everyone who offered suggestions and helped us with this work.'
        candidates=list(dict.fromkeys(spelling+['working','project','discussion','introduced','suggestions','noticed','change','everyone','offered','helped']))
        for target in mix(candidates)[:4]:
            passage=re.sub(r'\b'+target+r'\b','['+target+']',passage,count=1)
        blanks('lb',passage)
        site,event,items,*_=DATA[(n+11)%30].split('|')
        choices('lc',f'When I visited the {site} on {day}, I expected to spend the whole morning learning about {event}. Instead, the manager asked me to help prepare a display of {items}. I spent nearly three hours arranging everything and writing labels. It was a surprisingly enjoyable morning.',
                'What took up most of the visit?',[f'Preparing a display of {items}.'],['Interviewing the manager.','Attending a lecture.','Giving visitors directions.'])
        site,event,items,problem,action,*_=DATA[(n+17)%30].split('|')
        ending,word=action.rsplit(' ',1)
        choices('mw',f'The staff at the {site} wanted to improve the experience for visitors. They had noticed that {problem}. After hearing several different proposals, the team finally {ending}',
                'Which word completes the recording?',[word],mix([w for w in ('breakfast','traffic','windows','travel','piano','distance','summer','guide') if w!=word])[:3])
        site=DATA[(n+23)%30].split('|')[0]
        spoken=f'Everyone who comes to the {site} on {day} should collect a printed guide from the main desk. The guide contains a detailed map of the building and a list of upcoming events. Additional copies can be requested by telephone during regular office hours.'
        replacements={'printed':'digital','main':'side','desk':'gate','detailed':'simple','map':'picture','building':'garden','upcoming':'previous','telephone':'email','regular':'extended'}
        indices=mix([j for j,w in enumerate(spoken.split()) if w.strip('.') in replacements])[:4]
        edited=spoken.split()
        for j in indices:edited[j]=edited[j].replace(edited[j].strip('.'),replacements[edited[j].strip('.')])
        add('hi',audio=spoken,text=' '.join(edited),answer=sorted(indices))
        add('wd',audio=dictation,answer=dictation)
    return groups
