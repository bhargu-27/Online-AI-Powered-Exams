"""Editorial material for the additional CorePrep sets. Rows are append-only."""
# subject | venue | object | action | issue | response | concrete result | people | activity | reference | category
ROWS = """pottery|clay studio|kiln|fire the bowls|several bowls cracked during firing|the instructor introduced a slower cooling cycle|nearly every piece survived the next firing|potters|shaping the clay|a potter|makes bowls out of clay
cycling|bike shop|pump|inflate the tyres|customers kept borrowing tools without returning them|the mechanic installed a public repair stand|the shop spent less time replacing missing tools|cyclists|checking tyre pressure|a pedal|is the part of a bicycle you push down with your foot
photography|photo lab|camera|photograph the skyline|beginners struggled with the new cameras|the tutor paired each beginner with an experienced photographer|more students submitted pictures for the exhibition|photographers|adjusting the focus|a photographer|takes professional pictures with a camera
theatre|playhouse|curtain|rehearse the final scene|actors could barely hear the opening cue|the director added a light above the stage|the cast started every performance on time|actors|learning the script|an actor|plays a character on stage
fishing|harbour|net|unload the catch|discarded fishing lines were washing ashore|the crew placed collection bins along the dock|volunteers found less waste on the beach|fishers|sorting the catch|a net|catches fish in a mesh of connected threads
baking|bread shop|oven|bake the rolls|bread was often left over at closing time|the baker moved the last batch to an earlier slot and reduced its size|fewer loaves went to waste|bakers|mixing the dough|an oven|is a heated appliance used for baking bread
gardening|plant nursery|spade|plant the seedlings|young plants were drying out over the weekend|the team installed a drip irrigation system|the seedlings needed less attention on hot days|gardeners|preparing the soil|a gardener|looks after flowers and plants for a living
printing|print shop|printer|print the invitations|small errors were appearing on finished posters|the team required a signed proof before each run|the business used less paper on reprints|designers|checking the layout|a printer|produces paper copies of digital documents
carpentry|woodworking shop|saw|cut the boards|wooden panels rarely fitted the frames on the first try|the supervisor introduced a standard measuring guide|assembly took considerably less time|carpenters|measuring the boards|a carpenter|builds wooden furniture and cabinets
music|concert hall|piano|tune the instruments|late arrivals were interrupting the first song|the musicians added a short welcome before the performance|the audience settled down before the music began|musicians|reading sheet music|a pianist|plays the piano professionally
painting|art studio|brush|mix the colours|paint was drying out between classes|the teacher supplied small containers with tight lids|students could continue using the same colours for weeks|painters|sketching the outline|a brush|has bristles and is used to apply paint
sailing|marina|sail|prepare the boats|crews often waited for a vacant berth|the harbour office introduced scheduled arrivals|boats spent less time waiting offshore|sailors|tying knots|an anchor|keeps a boat in position by resting on the seabed
dance|dance academy|mirror|practise the routine|new dancers had trouble following the faster steps|the teacher recorded a demonstration at half speed|students mastered the difficult turns sooner|dancers|stretching before class|a dancer|performs movements to music on stage
tailoring|clothing shop|needle|repair the jackets|customers made repeated trips for simple alterations|the tailor reserved an hour for same day repairs|most customers collected their clothes in a single visit|tailors|taking measurements|a tailor|alters clothing to fit individual customers
hiking|trail centre|compass|mark the route|walkers kept missing a turn near the creek|the guides painted arrows on a wooden post|fewer people needed directions back to the entrance|hikers|reading the map|a compass|points north and helps you find your direction
skating|ice rink|skate|resurface the ice|rental queues stretched across the lobby|the rink separated returns from new rentals|families reached the ice sooner|skaters|fastening the skates|a rink|is the area of ice where people skate
cooking|training kitchen|pan|prepare the soup|trainees were wasting ingredients during demonstrations|the chef asked pairs to share a single work station|the kitchen spent less on supplies|cooks|chopping vegetables|a chef|is the head cook in a restaurant
archery|sports range|bow|set up the targets|beginners found the distant targets discouraging|the coach marked a shorter practice distance|more beginners returned for a second lesson|archers|checking the equipment|an arrow|is the pointed object shot from a bow
running|athletics track|stopwatch|time the runners|runners lost count of their laps during training|the coach added a digital lap counter|the team recorded more accurate training distances|runners|warming up|a stopwatch|measures the exact time taken to finish a race
camping|campground|tent|inspect the campsites|night arrivals had difficulty finding their sites|the manager installed reflective numbers beside each pitch|visitors found their places without disturbing others|campers|packing the tent|a tent|is a portable fabric shelter used for camping
rowing|boathouse|oar|launch the boats|crews were leaving equipment in the wrong places|the club gave each team a labelled shelf|morning practice started earlier|rowers|carrying the boats|an oar|is a long pole with a flat blade used for rowing
weaving|textile workshop|loom|weave the fabric|small bundles of thread were getting tangled|the instructor mounted separate reels on the wall|students spent more time weaving|weavers|choosing the thread|a loom|is a machine for weaving cloth
journalism|newsroom|microphone|interview the guests|reporters often contacted the same person twice|the editor introduced a shared interview calendar|the team covered a wider range of stories|reporters|checking the facts|a journalist|collects news and writes reports for a newspaper
astronomy|observatory|telescope|observe the planets|street lights made faint stars difficult to see|the town fitted shields to nearby lamps|visitors could see more of the night sky|astronomers|studying star charts|a telescope|makes distant stars and planets appear closer
floristry|flower market|vase|arrange the flowers|fresh flowers wilted in the afternoon sun|the vendors moved the display under a canopy|more bouquets stayed fresh until closing time|florists|trimming the stems|a florist|arranges and sells flowers
football|stadium|goalpost|mark the pitch|spectators had trouble finding the correct entrance|the club printed gate numbers in colour on tickets|the queues cleared before the match began|players|passing the ball|a referee|enforces the rules during a football match
skiing|mountain lodge|ski pole|check the slopes|visitors often took the wrong pair of skis|the lodge supplied matching tags for each pair|staff handled fewer reports of lost equipment|skiers|fitting ski boots|a skier|travels down snowy slopes on skis
beekeeping|honey farm|hive|collect the honey|visitors were getting too close to working hives|the farmer created a viewing area behind glass|school groups could watch the bees from a distance|beekeepers|examining the hives|a beekeeper|looks after colonies of bees""".splitlines()

# Each entry provides an independent email situation and a second request.
MAIL = """a missing deposit refund|the finance office|send a copy of the payment record|a neighbourhood cleanup|the residents association|lend us gloves and bags
a parcel left at the wrong address|the courier service|arrange another delivery|a retirement dinner|the restaurant manager|reserve a quiet table
a faulty washing machine|the appliance store|book a service visit|a student exhibition|the gallery director|provide space for our work
a broken lock on the main door|the building manager|replace the lock|a staff training day|the operations manager|approve a revised schedule
a cancelled bus service|the transit office|explain the alternative routes|a charity auction|a local business owner|donate a small prize
an incorrect phone bill|the billing team|correct the balance|a family reunion|the hotel manager|offer a group rate
a double booking for a meeting room|the reception team|find another room|a weekend reading club|the librarian|help us select suitable books
a damaged suitcase|the airline|explain the claims process|a youth tournament|the school principal|let us use the gym
an unexpected parking charge|the parking office|review the charge|a team lunch|your supervisor|approve a small budget
a noisy ventilation system|the maintenance team|inspect the fan|a community concert|a local band|perform for the audience
a delay in receiving a certificate|the registrar|issue a temporary letter|a school trip|the museum director|arrange a guided tour
a mistake on a payslip|the payroll team|verify the hours worked|a product launch|a local reporter|cover the event
a cancelled appointment|the clinic receptionist|offer a new appointment|a career fair|a former colleague|speak to recent graduates
a flooded storage unit|the storage company|provide a dry unit|a language workshop|the adult education coordinator|recommend an instructor
a missing textbook order|the bookstore|track the shipment|a tree planting day|the parks department|supply young trees
a repeated internet outage|the service provider|check the connection|a holiday meal|a catering company|suggest vegetarian dishes
an inaccessible building entrance|the facilities manager|provide a temporary ramp|a safety presentation|the fire department|send a guest speaker
a lost travel pass|the ticket office|issue a replacement pass|a weekend market|the city clerk|explain the permit process
a subscription renewed by mistake|the publisher|reverse the renewal|a reunion picnic|the park manager|reserve a covered area
a missed recycling collection|the local council|arrange another pickup|a volunteer orientation|the community centre|provide chairs and tables
an incomplete furniture delivery|the warehouse manager|send the missing items|a dance performance|a costume designer|help with the outfits
an error on a rental agreement|the leasing agent|send a corrected agreement|a winter clothing drive|a local charity|collect the donated items
a damaged bicycle rack|the property manager|repair the rack|a science demonstration|a university lecturer|bring a working model
a timetable conflict|the course coordinator|move me to another session|a public debate|a radio presenter|moderate the discussion
an expired discount voucher|the customer service team|extend the expiry date|a senior fitness class|the recreation director|arrange a trial lesson
a delayed reimbursement|the accounts team|confirm the payment date|a book launch|the author|sign copies for our guests
an incorrect name on a booking|the travel agent|amend the passenger details|a cooking demonstration|a local chef|share a simple recipe
a defective computer monitor|the electronics store|exchange the monitor|a recycling campaign|a school administrator|distribute our information sheets""".splitlines()

SHORT = [
    "Which month follows March?|April;What do you use to unlock a door?|A key;What is the opposite of wide?|Narrow;Which meal is normally eaten in the morning?|Breakfast",
    "Which shape has three straight sides?|A triangle;What is the open area between two hills called?|A valley;Which season comes after winter?|Spring;What is frozen water called?|Ice",
    "What is the largest ocean on Earth?|The Pacific;What do we call a person who studies rocks?|A geologist;Where do you go to borrow books?|A library;How many months make up a quarter of a year?|Three",
    "What is the opposite of expensive?|Cheap or inexpensive;What do we call a baby dog?|A puppy;Which device tells you how much something weighs?|A scale;How many hours are in half a day?|Twelve",
    "What colour do you get by mixing red and white paint?|Pink;Which part of a tree grows underground?|Roots;What do you call an animal that eats only plants?|A herbivore;Where do passengers wait for a train at a station?|A platform",
    "Which day comes before Thursday?|Wednesday;What do we call a person who treats sick animals?|A vet;Which part of a book lists chapters and page numbers?|Table of contents;How many sides does a hexagon have?|Six",
    "What is the main currency of Japan?|The yen;Which piece of clothing covers your hands in winter?|Gloves or mittens;What do you call a person who repairs pipes?|A plumber;Which sense lets you detect a perfume?|Smell",
    "Which planet do we live on?|Earth;What is the opposite of increase?|Decrease;How many years are in a century?|One hundred;What do you call a book of maps?|An atlas",
    "What is the day after today called?|Tomorrow;What do you use to cut paper by hand?|Scissors;What kind of shop sells medicine?|A pharmacy;Which direction is opposite to east?|West",
    "What is the person who writes a book called?|An author;How many wheels does a tricycle have?|Three;Which room in a home is used to prepare meals?|A kitchen;What is the opposite of temporary?|Permanent",
    "What is the capital of Canada?|Ottawa;Which animal produces wool for sweaters?|A sheep;What kind of footwear is worn inside ice skates for warmth?|Socks;What is the name of a doctor who cares for teeth?|A dentist",
    "What do you call water falling from clouds in liquid form?|Rain;What do you use to erase a pencil mark?|An eraser;How many seconds are in two minutes?|One hundred and twenty;Where does a judge usually hear a case?|A courtroom",
    "What do you call a house with just one storey?|A bungalow;What does a red traffic light mean?|Stop;Which organ pumps blood around the body?|The heart;Which metal is attracted to a magnet, iron or gold?|Iron",
    "What is a written record of a meeting called?|Minutes;How many days are in a fortnight?|Fourteen;What do we call the person who delivers letters?|A mail carrier;Which season comes just before winter?|Autumn or fall",
    "What do you call the place where planes land and take off?|An airport;What does a caterpillar become after leaving its chrysalis?|A butterfly;What is the opposite of shallow?|Deep;What do you use to keep rain off your head outdoors?|An umbrella",
    "Which number comes after ninety nine?|One hundred;What do we call a person who designs buildings?|An architect;What is the first day of the working week for most office workers?|Monday;What colour is a ripe lemon?|Yellow",
    "Which animal is known for its long trunk?|An elephant;What do you call the money paid to live in a rented apartment?|Rent;How many days are in a leap year?|Three hundred and sixty six;What kind of bag is carried on both shoulders?|A backpack",
    "What is the opposite of arrival?|Departure;What is the person who receives a letter called?|The recipient;Which part of your body do headphones cover?|Ears;How many equal parts make up a pair?|Two",
    "On which continent is Brazil located?|South America;What do you call a doctor who performs operations?|A surgeon;Which punctuation mark ends a direct question?|A question mark;When is the sun normally highest in the sky?|Noon",
    "What is the opposite of victory?|Defeat;Which farm animal lays the eggs commonly used in baking?|A chicken;Where are paintings usually displayed for the public?|An art gallery;What do you call someone who translates speech in real time?|An interpreter",
    "Which part of a car is used to slow it down?|The brake;What is half of fifty?|Twenty five;Which document shows your purchases after you pay at a store?|A receipt;What is the opposite of noisy?|Quiet",
    "How many minutes are in three hours?|One hundred and eighty;What is a person who buys goods from a shop called?|A customer;What do you use to fasten two pieces of paper temporarily?|A paper clip;Which instrument has black and white keys and strings inside?|A piano",
    "What is the opposite of empty?|Full;What is the name of the star closest to Earth?|The sun;What do you call a person who studies the past?|A historian;How many centimetres are in a metre?|One hundred",
    "What is the main language spoken in France?|French;What do you call the person in charge of a school?|The principal;What is the opposite of include?|Exclude;What is the name of the meal usually eaten around noon?|Lunch",
    "What does a clock measure?|Time;Which part of a bird helps it fly?|Its wings;What is a building where old objects are exhibited called?|A museum;What do we call the person who leads an orchestra?|A conductor",
    "How many players are on the court for one basketball team at a time?|Five;Which vehicle carries sick people to hospital?|An ambulance;What is the opposite of smooth?|Rough;Which part of a letter normally contains the sender’s name at the end?|The signature",
    "What do you call someone who travels on foot?|A pedestrian;What is the colour of fresh snow?|White;What do you call the money you earn for each hour of work?|An hourly wage;Which day falls between Friday and Sunday?|Saturday",
    "What do you use to look at very small cells?|A microscope;Which natural material do silkworms produce?|Silk;What do you call a person who makes bread for a living?|A baker;How many letters are in the English alphabet?|Twenty six"
]
