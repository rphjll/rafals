--
-- PostgreSQL database dump
--

\restrict JFphajyXtPaevcCCPPS14pVMWJ1VHEYjNfkS58MJspgNbNG9zcLLz934oNEH6fs

-- Dumped from database version 18.6 (Debian 18.6-1.pgdg13+2)
-- Dumped by pg_dump version 18.6 (Debian 18.6-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: metier; Type: TABLE DATA; Schema: public; Owner: rafals_user
--

COPY public.metier (id, categorie_id, code, nom, mots_cles, est_active, siret_obligatoire) FROM stdin;
1	1	plombier	Plombier	{plomberie,fuite,chauffagiste,sanitaire,robinet,chauffe-eau,debouchage}	t	t
2	1	electricien	Électricien	{electricite,prise,"tableau electrique",panne,eclairage,"mise aux normes"}	t	t
3	1	chauffagiste	Chauffagiste	{chaudiere,chauffage,"entretien chaudiere",radiateur}	t	t
4	1	climatisation	Climatisation / Pompe à chaleur	{clim,climatiseur,"pompe a chaleur",pac,frigoriste}	t	t
5	1	serrurier	Serrurier	{serrure,"porte claquee",cle,blindage,"depannage serrure"}	t	t
6	1	menuisier	Menuisier / Ébéniste	{menuiserie,bois,"meuble sur mesure",porte,fenetre,placard}	t	t
7	1	peintre	Peintre en bâtiment	{peinture,murs,plafond,"papier peint",decoration}	t	t
8	1	plaquiste	Plaquiste	{placo,placoplatre,cloison,"faux plafond",isolation}	t	t
9	1	carreleur	Carreleur	{carrelage,faience,sol,"salle de bain"}	t	t
10	1	macon	Maçon	{maconnerie,mur,beton,terrasse,dalle,extension}	t	t
11	1	couvreur	Couvreur / Zingueur	{toiture,toit,tuiles,gouttiere,zinc,"fuite toit"}	t	t
12	1	facadier	Façadier / Ravalement	{facade,ravalement,crepi,enduit}	t	t
13	1	poseur-sols	Poseur de sols / Parquet	{parquet,sol,lino,moquette,stratifie,ponçage}	t	t
14	1	cuisiniste	Cuisiniste / Salles de bain	{cuisine,"salle de bain","pose cuisine",amenagement}	t	t
15	1	vitrier	Vitrier	{vitre,vitrage,"fenetre cassee","double vitrage",miroir}	t	t
16	1	storiste	Stores / Volets	{"volet roulant",store,banne,"motorisation volet"}	t	t
19	1	ramoneur	Ramoneur	{ramonage,cheminee,poele,conduit}	t	t
20	1	pisciniste	Pisciniste / Entretien piscine	{piscine,"entretien piscine",spa,jacuzzi}	t	t
21	1	architecte-interieur	Architecte d'intérieur / Décorateur	{"decoration interieur",amenagement,"home staging",plans}	t	t
22	1	diagnostiqueur	Diagnostiqueur immobilier	{diagnostic,dpe,amiante,plomb,electricite,vente,location}	t	t
23	1	domoticien	Domotique / Alarmes	{alarme,videosurveillance,domotique,interphone,camera}	t	t
24	1	antenniste	Antenniste / Parabole	{antenne,tnt,parabole,satellite,"reception tv"}	t	t
30	2	desinsectisation	Désinsectisation / Dératisation	{"punaises de lit",cafards,rats,souris,guepes,nuisibles,frelons}	t	t
33	3	paysagiste	Paysagiste	{"amenagement jardin",plantation,massif,gazon,arrosage}	t	t
34	3	elagueur	Élagueur / Abattage	{elagage,arbre,abattage,"taille haie",dessouchage}	t	t
36	3	terrassier	Terrassier	{terrassement,tranchee,allee,"mini pelle"}	t	t
37	3	cloture	Clôtures / Portails	{cloture,portail,grillage,palissade}	t	t
40	4	barbier	Barbier	{barbe,rasage,"coupe homme"}	t	t
41	4	estheticienne	Esthéticienne	{institut,epilation,"soin visage",beaute}	t	t
42	4	onglerie	Onglerie / Prothésiste ongulaire	{ongles,manucure,"pose gel","vernis semi permanent","nail art"}	t	t
43	4	maquillage	Maquilleur / Maquilleuse	{maquillage,mariage,"make up"}	t	t
44	4	cils	Extensions de cils / Regard	{cils,rehaussement,sourcils,microblading}	t	t
45	4	massage	Masseur / Masseuse bien-être	{massage,relaxation,spa,modelage}	t	t
47	4	tatoueur	Tatoueur / Pierceur	{tatouage,tattoo,piercing}	t	t
49	5	kinesitherapeute	Kinésithérapeute	{kine,reeducation,massage,dos}	t	t
38	4	coiffure	Coiffeur / Coiffeuse	{coiffure,coupe,couleur,brushing,salon,"coiffure a domicile","coupe a domicile"}	t	t
39	4	coiffure-domicile	Coiffeur / Coiffeuse à domicile	{"coiffure a domicile","coupe a domicile"}	f	t
46	5	sophrologue	Sophrologue	{sophrologie,stress,relaxation,sommeil}	t	t
50	5	infirmier	Infirmier / Infirmière	{infirmiere,"soins a domicile","prise de sang",pansement,piqure}	t	t
51	5	osteopathe	Ostéopathe	{osteo,dos,douleurs,bebe}	t	t
52	5	psychologue	Psychologue / Thérapeute	{psy,therapie,ecoute,anxiete}	t	t
53	5	orthophoniste	Orthophoniste	{ortho,langage,parole,dyslexie}	t	t
54	5	podologue	Pédicure-podologue	{podologue,pieds,semelles,pedicure}	t	t
55	5	dieteticien	Diététicien / Nutritionniste	{dietetique,nutrition,regime,alimentation}	t	t
56	5	sage-femme	Sage-femme	{grossesse,accouchement,suivi,"reeducation perineale"}	t	t
57	5	naturopathe	Naturopathe / Médecines douces	{naturopathie,"medecine douce",plantes}	t	t
58	5	ergotherapeute	Ergothérapeute	{ergo,handicap,autonomie,amenagement}	t	t
59	5	psychomotricien	Psychomotricien	{psychomotricite,enfant,motricite}	t	t
61	6	assistante-maternelle	Assistante maternelle	{"nounou agreee",creche,bebe,"garde a la journee"}	t	t
71	7	moniteur-conduite	Moniteur de conduite	{permis,"auto ecole","conduite accompagnee",code}	t	t
73	8	coach-sportif	Coach sportif	{fitness,musculation,"remise en forme","perte de poids","personal trainer"}	t	t
74	8	yoga	Professeur de yoga / Pilates	{yoga,pilates,meditation,stretching}	t	t
75	8	arts-martiaux	Arts martiaux / Boxe	{boxe,judo,karate,"self defense","krav maga"}	t	t
76	8	danse	Professeur de danse	{danse,salsa,rock,"hip hop","danse classique"}	t	t
77	8	equitation	Moniteur d'équitation	{equitation,cheval,poney,"balade a cheval"}	t	t
78	8	sports-nautiques	Moniteur de surf / Sports nautiques	{surf,voile,paddle,kitesurf,plongee}	t	t
79	8	guide	Guide / Accompagnateur randonnée	{randonnee,guide,montagne,visite,balade}	t	t
80	8	tennis	Professeur de tennis / Padel	{tennis,padel,raquette}	t	t
81	8	natation	Maître-nageur / Cours de natation	{natation,piscine,"apprendre a nager",aquagym}	t	t
87	9	traiteur	Traiteur	{traiteur,buffet,cocktail,repas,reception}	t	t
88	9	chef-domicile	Chef à domicile	{chef,"cuisinier a domicile","repas prive",diner}	t	t
89	9	patissier-evenements	Pâtissier pour événements	{gateau,"wedding cake","gateau anniversaire","pieces montees"}	t	t
97	10	educateur-canin	Éducateur canin	{"education chien",dressage,comportement}	t	t
98	10	veterinaire	Vétérinaire	{veto,"soins animaux",vaccins,"a domicile"}	t	t
99	10	marechal-ferrant	Maréchal-ferrant	{ferrage,cheval,sabots}	t	t
102	11	carrossier	Carrossier	{carrosserie,rayure,bosse,"peinture auto"}	t	t
104	11	depannage-auto	Dépannage / Remorquage	{depanneuse,remorquage,panne,batterie}	t	t
105	11	moto	Mécanicien moto / Scooter	{moto,scooter,"deux roues"}	t	t
106	11	velo	Réparation de vélos	{velo,cycliste,crevaison,"entretien velo",trottinette}	t	t
107	11	demenageur	Déménageur	{demenagement,"transport meubles","monte meuble"}	t	t
108	11	chauffeur	Chauffeur privé / VTC	{vtc,chauffeur,taxi,transport,aeroport}	t	t
109	11	coursier	Coursier / Livraison	{livraison,course,colis}	t	t
110	11	controle-technique	Contrôle technique	{"controle technique",ct,"visite technique"}	t	t
118	12	comptable	Comptable / Aide à la gestion	{comptabilite,declaration,bilan,gestion}	t	t
120	13	aide-domicile	Aide à domicile / Seniors	{"aide a domicile","personne agee","auxiliaire de vie",accompagnement}	t	t
128	14	autre	Autre	{autre,divers}	t	t
17	1	multiservices	Homme toutes mains / Multiservices	{bricolage,"petits travaux","montage meuble",reparation,bricoleur}	t	f
18	1	montage-meubles	Montage de meubles	{"montage meuble",ikea,assemblage,kit}	t	f
25	2	menage	Femme / Homme de ménage	{menage,nettoyage,"entretien maison","aide menagere"}	t	f
26	2	repassage	Repassage	{repasser,linge,"pressing a domicile"}	t	f
27	2	vitres	Nettoyage de vitres	{"laveur de vitres",vitres,"baies vitrees"}	t	f
28	2	grand-nettoyage	Grand nettoyage / Fin de chantier	{"nettoyage fin de bail","fin de chantier","remise en etat",demenagement}	t	f
29	2	nettoyage-textiles	Nettoyage de canapés et tapis	{canape,tapis,moquette,matelas,shampouineuse}	t	f
31	2	debarras	Débarras / Vide-maison	{debarras,"vide grenier","vider cave",encombrants,succession}	t	f
32	3	jardinier	Jardinier	{jardin,tonte,pelouse,desherbage,"entretien jardin"}	t	f
35	3	taille-haies	Taille de haies	{haie,taille,thuya,arbustes}	t	f
48	4	relooking	Conseil en image / Relooking	{relooking,style,colorimetrie,"garde robe"}	t	f
60	6	garde-enfants	Garde d'enfants / Baby-sitting	{"baby sitter",babysitting,nounou,garde,"sortie d ecole"}	t	f
62	6	aide-devoirs	Aide aux devoirs	{devoirs,primaire,college,"accompagnement scolaire"}	t	f
63	6	animateur-enfants	Animateur / Anniversaires enfants	{anniversaire,"animation enfants",magicien,clown,"maquillage enfant"}	t	f
64	7	soutien-scolaire	Soutien scolaire	{"cours particuliers",maths,francais,physique,bac,brevet}	t	f
65	7	cours-langues	Cours de langues	{anglais,espagnol,allemand,italien,arabe,chinois,fle}	t	f
66	7	cours-musique	Cours de musique	{piano,guitare,violon,batterie,chant,solfege}	t	f
103	11	lavage-auto	Lavage / Nettoyage auto	{"lavage voiture","nettoyage interieur",detailing}	t	f
130	1	cordiste	Cordiste	{"travaux en hauteur",corde,facade}	t	t
100	11	mecanicien	Mécanicien	{garage,"reparation voiture",vidange,entretien,freins,"mecanique a domicile","vidange a domicile"}	t	t
101	11	mecanicien-domicile	Mécanicien à domicile	{"mecanique a domicile","vidange a domicile"}	f	t
67	7	cours-informatique	Cours d'informatique	{ordinateur,internet,smartphone,bureautique,seniors}	t	f
68	7	cours-cuisine	Cours de cuisine / Pâtisserie	{cuisine,patisserie,"atelier culinaire"}	t	f
69	7	cours-dessin	Cours de dessin / Peinture	{dessin,peinture,"arts plastiques",aquarelle}	t	f
70	7	cours-couture	Cours de couture	{couture,"machine a coudre",tricot}	t	f
72	7	formateur	Formateur / Consultant	{formation,"coaching professionnel",bilan}	t	f
82	9	photographe	Photographe	{photo,shooting,mariage,portrait,bapteme,naissance}	t	f
83	9	videaste	Vidéaste	{video,"film mariage",montage,drone}	t	f
84	9	dj	DJ / Animation musicale	{dj,musique,soiree,sono,animation}	t	f
85	9	musicien	Musicien / Chanteur	{musicien,chanteur,groupe,orchestre,ceremonie}	t	f
86	9	wedding-planner	Organisateur de mariage / d'événements	{"wedding planner","organisation mariage",evenement}	t	f
90	9	decoration-evenements	Décorateur d'événements	{"decoration mariage",fleurs,ballons,deco}	t	f
91	9	location-fete	Location matériel de fête / Photobooth	{location,photobooth,tente,sono,vaisselle}	t	f
92	9	fleuriste-evenements	Fleuriste pour événements	{fleurs,"bouquet mariee","compositions florales"}	t	f
93	9	magicien	Magicien	{magie,spectacle,"close up"}	t	f
94	10	toiletteur	Toiletteur	{toilettage,chien,chat,tonte,bain}	t	f
95	10	pet-sitter	Pet-sitter / Garde d'animaux	{"garde chat","garde chien",visites,pension}	t	f
96	10	promeneur-chiens	Promeneur de chiens	{"promenade chien","dog walker",sortie}	t	f
111	12	depannage-informatique	Dépannage informatique	{ordinateur,pc,virus,lenteur,wifi,installation}	t	f
112	12	reparation-telephone	Réparation de téléphones	{smartphone,"ecran casse",batterie,iphone}	t	f
113	12	developpeur-web	Création de sites web	{"site internet",developpeur,web,"e commerce"}	t	f
114	12	graphiste	Graphiste	{logo,flyer,"carte de visite","identite visuelle"}	t	f
115	12	secretariat	Secrétariat / Assistance administrative	{secretaire,papiers,administratif,courriers,classement}	t	f
116	12	redacteur	Rédacteur / Correcteur	{redaction,correction,relecture,cv,"lettre de motivation"}	t	f
117	12	traducteur	Traducteur	{traduction,interprete,anglais}	t	f
119	12	community-manager	Community manager	{"reseaux sociaux",instagram,facebook,communication}	t	f
121	13	courses	Courses et accompagnement	{"faire les courses","accompagnement rendez vous",sorties}	t	f
122	13	retouches	Couturière / Retouches	{retouche,ourlet,couture,"reparation vetement"}	t	f
123	13	cordonnier	Cordonnier / Clés	{cordonnerie,chaussures,cles,talons}	t	f
124	13	conciergerie	Conciergerie / Location saisonnière	{airbnb,conciergerie,"remise des cles","menage location"}	t	f
125	13	ecrivain-public	Écrivain public	{courrier,lettre,demarches,formulaire}	t	f
126	13	reparation-electromenager	Réparation d'électroménager	{"lave linge",frigo,"lave vaisselle",four,electromenager}	t	f
127	13	horloger	Horloger	{montre,pile,bracelet,"reparation montre"}	t	f
\.


--
-- Name: metier_id_seq; Type: SEQUENCE SET; Schema: public; Owner: rafals_user
--

SELECT pg_catalog.setval('public.metier_id_seq', 130, true);


--
-- PostgreSQL database dump complete
--

\unrestrict JFphajyXtPaevcCCPPS14pVMWJ1VHEYjNfkS58MJspgNbNG9zcLLz934oNEH6fs

