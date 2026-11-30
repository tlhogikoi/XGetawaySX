import { useEffect, type ReactNode } from "react";
import { ArrowRight, BookOpen, Compass, Globe2, Heart, HeartHandshake, Mail, Palette, ShieldCheck, Sparkles, UsersRound } from "lucide-react";
import "./site-pages.css";

type PageKey = "about" | "services" | "trips" | "contact";

const page = (): PageKey => {
  const segment = window.location.pathname.replace(/\/$/, "").split("/").pop();
  return segment === "about" || segment === "services" || segment === "trips" || segment === "contact" ? segment : "about";
};

const pageContent = {
  about: {
    eyebrow: "OUR STORY",
    title: "We created the journeys we wanted to take.",
    intro: "XGetawaySX began with a simple desire to explore — and the realisation that the best journeys can bring together people, cultures and perspectives that might never otherwise meet.",
  },
  services: {
    eyebrow: "HOW WE HELP",
    title: "One journey. More ways to experience it.",
    intro: "Explore independently, bring your own ideas or ask for help shaping a getaway. The platform is being developed around the needs of travellers and trusted local providers.",
  },
  trips: {
    eyebrow: "FIND YOUR NEXT ESCAPE",
    title: "A getaway that means something.",
    intro: "Explore the kinds of journeys XGetawaySX is designed to support. Organised departures and bookable offers will appear here only when their details have been confirmed.",
  },
  contact: {
    eyebrow: "LET'S CONNECT",
    title: "Your next conversation starts here.",
    intro: "Whether you are planning a getaway, operate a tourism business or want to learn more about the platform, choose the route that best describes your enquiry.",
  },
};

const serviceItems = [
  { icon: Compass, title: "Discover places & experiences", text: "Explore destinations, accommodation, activities and tourism services from participating providers." },
  { icon: Sparkles, title: "Plan a more personal escape", text: "Build ideas around your interests, travel style and preferences, with AI-assisted suggestions planned as a support tool—not a substitute for verified facts." },
  { icon: HeartHandshake, title: "Get human assistance", text: "A concierge pathway is planned for travellers who would rather discuss their needs with a person when assistance is available." },
  { icon: ShieldCheck, title: "Travel with clearer information", text: "Provider details, terms, availability and payment steps should be clear before a traveller commits to a booking." },
];

const tripTypes = [
  { number: "01", title: "Romance & couples", text: "Thoughtful breaks for two, from quiet retreats to shared adventures.", image: "https://images.unsplash.com/photo-1516589178581-6cd7833ae3b2?auto=format&fit=crop&w=1000&q=85", alt: "Couple enjoying a romantic moment outdoors", position: "center 48%" },
  { number: "02", title: "Family & togetherness", text: "Time away designed around family moments and different ages.", image: "https://images.unsplash.com/photo-1511895426328-dc8714191300?auto=format&fit=crop&w=1000&q=85", alt: "Family spending quality time together", position: "center 45%" },
  { number: "03", title: "Wellness & rejuvenation", text: "Space to slow down, recharge and focus on wellbeing.", image: "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=1000&q=85", alt: "Peaceful spa and wellness retreat", position: "center 50%" },
  { number: "04", title: "Adventure & exploration", text: "Outdoor experiences, road trips and new places to discover.", image: "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85", alt: "Mountain landscape for an outdoor adventure", position: "center 50%" },
  { number: "05", title: "Heritage & culture", text: "Get closer to local stories, traditions, food and cultural experiences.", image: "https://images.unsplash.com/photo-1518998053901-5348d3961a04?auto=format&fit=crop&w=1000&q=85", alt: "Historic architecture and cultural heritage", position: "center 50%" },
  { number: "06", title: "Business Class", text: "Leisure-first social getaways with room to connect and network.", image: "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1000&q=85", alt: "Modern lounge space for connection and networking", position: "center 50%" },
  { number: "07", title: "Friends & group escapes", text: "Shared experiences for friends, communities and organised groups.", image: "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=1000&q=85", alt: "Friends enjoying time together outdoors", position: "center 45%" },
  { number: "08", title: "Luxury & exclusive escapes", text: "Special-occasion stays and elevated experiences.", image: "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1000&q=85", alt: "Luxury resort swimming pool", position: "center 50%" },
  { number: "09", title: "Seasonal & holiday specials", text: "Getaway inspiration for changing seasons and holiday periods.", image: "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1000&q=85", alt: "Scenic landscape in a beautiful travel season", position: "center 50%" },
  { number: "10", title: "Solo travel & self-discovery", text: "Make room for independence, reflection and discovery.", image: "https://images.unsplash.com/photo-1500534623283-312aade485b7?auto=format&fit=crop&w=1000&q=85", alt: "A solo traveller exploring a scenic destination", position: "center 50%" },
  { number: "11", title: "Family homes & smart stays", text: "Discover home-style stays and accommodation suited to your trip.", image: "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=1000&q=85", alt: "Welcoming holiday home surrounded by greenery", position: "center 50%" },
  { number: "12", title: "Road trips & discovery", text: "Flexible journeys that make the route part of the experience.", image: "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=1000&q=85", alt: "Open road winding through a scenic landscape", position: "center 50%" },
];

function Shell({ children, current }: { children: ReactNode; current: PageKey }) {
  return <main className="site-pages">
    <header className="site-pages-nav">
      <a className="site-pages-brand" href="/" aria-label="XGetawaySX home"><span>X</span>GETAWAYS<span>X</span></a>
      <nav aria-label="Main navigation">
        <a href="/about/" aria-current={current === "about" ? "page" : undefined}>About</a><a href="/services/" aria-current={current === "services" ? "page" : undefined}>Services</a><a href="/trips/" aria-current={current === "trips" ? "page" : undefined}>Trips</a><a href="/destinations/">Destinations</a><a href="/gallery/">Gallery</a>
      </nav>
      <a className="site-pages-account" href="/account/">My account <ArrowRight size={15}/></a>
    </header>
    {children}
    <footer className="site-pages-footer"><a href="/">XGETAWAYS<span>X</span></a><span>TRAVEL THROUGH US.</span><div><a href="/about/">About</a><a href="/services/">Services</a><a href="/trips/">Trips</a><a href="/contact/">Contact</a><a href="/faq/">FAQs</a><a href="/booking-process/">Booking</a><a href="/cancellation-policy/">Cancellations</a><a href="/privacy/">Privacy</a></div><small>© {new Date().getFullYear()} XGetawaySX. Discover. Escape. Experience.</small></footer>
  </main>;
}

function PageHero({ current }: { current: PageKey }) {
  const item = pageContent[current];
  return <section className="site-pages-hero">
    <p className="site-pages-eyebrow"><Globe2 size={15}/>{item.eyebrow}</p>
    <h1>{item.title}</h1>
    <p>{item.intro}</p>
    <div className="site-pages-hero-actions"><a className="site-pages-primary" href={current === "trips" ? "/destinations/" : "/account/"}>{current === "trips" ? "Explore destinations" : "Start planning"} <ArrowRight size={16}/></a><a className="site-pages-secondary" href="/contact/">Talk to us</a></div>
  </section>;
}

function AboutPage() {
  const pillars = [
    { icon: UsersRound, number: "01", title: "Connection", text: "Bringing together people from different cultures, beliefs, generations and walks of life through shared journeys." },
    { icon: Palette, number: "02", title: "Art & culture", text: "Experiencing the music, food, art, fashion, heritage, traditions and creative expression that give every place its character." },
    { icon: Compass, number: "03", title: "Discovery", text: "Exploring beyond familiar surroundings — from a nearby weekend escape to a journey across borders." },
    { icon: BookOpen, number: "04", title: "Learning & perspective", text: "Making room for meaningful conversations, curiosity and the chance to see the world through someone else's eyes." },
    { icon: Sparkles, number: "05", title: "Innovation", text: "Using AI and thoughtful technology to make discovering, shaping and personalising travel easier." },
  ];
  return <>
    <section className="about-origin">
      <div className="about-origin-copy">
        <p className="site-pages-eyebrow">IT STARTED WITH A FEELING</p>
        <h2>The journey began before the first trip.</h2>
        <p>I wanted to travel. To see new places, take spontaneous trips and experience more of the world. But the people around me didn't always share that same enthusiasm. The desire was there; finding people who wanted to go was the difficult part.</p>
        <p>So instead of waiting for the right company, I decided to create the opportunity I was looking for. A space where people who love exploring could find one another, travel together and make room for new friendships and unexpected conversations.</p>
        <p className="about-origin-emphasis">That idea became XGetawaySX.</p>
      </div>
      <div className="about-origin-image">
        <img src="https://images.unsplash.com/photo-1527529482837-4698179dc6ce?auto=format&fit=crop&w=1200&q=85" alt="Friends sharing a moment together outdoors" loading="lazy"/>
        <span>Different stories. One shared journey.</span>
      </div>
    </section>
    <section className="about-belief">
      <p className="site-pages-eyebrow">WHAT WE BELIEVE</p>
      <h2>Travel is about more than where you go.</h2>
      <p>A weekend away in your own country can be just as meaningful as travelling across the world. It can introduce you to a new place, a different way of life, a new friend or an idea that stays with you long after you return.</p>
      <p>We want to create opportunities for people who may never have crossed paths to share a table, a road, a trail, a story or simply a conversation. You don't need an established travel group to experience the world. Sometimes, you just need an open mind and a willingness to go.</p>
    </section>
    <section className="about-pillars">
      <div className="about-section-heading"><div><p className="site-pages-eyebrow">THE PHILOSOPHY</p><h2>Five ideas at the heart of every journey.</h2></div><p>These principles shape the experiences we seek to create — and the platform we are building around them.</p></div>
      <div className="about-pillar-grid">{pillars.map(({icon: Icon,number,title,text})=><article key={number}><div className="about-pillar-icon"><Icon size={22}/></div><span>{number} / OUR PILLARS</span><h3>{title}</h3><p>{text}</p></article>)}</div>
    </section>
    <section className="about-culture">
      <img src="https://images.unsplash.com/photo-1504609813442-a8924e83f76e?auto=format&fit=crop&w=1200&q=85" alt="A vibrant cultural festival with people celebrating" loading="lazy"/>
      <div><p className="site-pages-eyebrow">ART, CULTURE & HUMAN EXPRESSION</p><h2>Every place has a story. Every culture has a voice.</h2><p>From traditional music and dance to contemporary art, local cuisine, architecture, fashion, heritage and community traditions, we want our journeys to go beyond sightseeing.</p><p>We encourage travellers to engage with local culture respectfully, appreciate different forms of expression and discover the shared human experiences that connect us.</p></div>
    </section>
    <section className="about-evolution">
      <div className="about-evolution-icon"><Sparkles size={25}/></div>
      <div><p className="site-pages-eyebrow">WHERE THE VISION IS GOING</p><h2>Human connection, enhanced by intelligent technology.</h2><p>As the idea grew, so did the possibilities. We saw how AI could help people turn a travel idea into a more personal journey — making it easier to discover destinations, explore experiences and receive recommendations shaped around their interests.</p><p>Technology is here to support the experience, not replace the human connections that inspired XGetawaySX.</p></div>
    </section>
    <section className="about-future">
      <div><p className="site-pages-eyebrow">STARTING LOCALLY. THINKING GLOBALLY.</p><h2>From local escapes to a world of possibilities.</h2><p>Our journey starts in South Africa, celebrating the extraordinary places, people and cultures close to home. As our community and trusted provider network grow, so will our horizons.</p></div>
      <div className="about-future-quote"><Heart size={25}/><blockquote>Sometimes the best part of travelling isn't where you go, but who you meet along the way.</blockquote><span>XGETAWAYSX · TRAVEL THROUGH US.</span></div>
    </section>
    <section className="about-cta"><div><p className="site-pages-eyebrow">YOUR STORY CAN BE PART OF OURS</p><h2>Come curious. Leave with stories.</h2><p>Find your next experience, explore somewhere new and meet people who are just as ready to discover.</p></div><a className="site-pages-primary" href="/trips/">Explore getaway experiences <ArrowRight size={16}/></a></section>
  </>;
}

function ServicesPage() {
  return <><section className="site-pages-intro"><p className="site-pages-eyebrow">TRAVELLER SERVICES</p><h2>Choose how you want to travel.</h2><p>Use the platform to explore independently or request help with planning. Specific services depend on provider participation and operational availability.</p></section><section className="site-pages-service-grid">{serviceItems.map(({icon: Icon,title,text})=><article key={title}><div><Icon size={23}/></div><h3>{title}</h3><p>{text}</p></article>)}</section><section className="site-pages-partner-callout"><div><p className="site-pages-eyebrow">FOR ACCOMMODATION & TOURISM PROVIDERS</p><h2>Put your experience on the map.</h2><p>Partner onboarding is designed for accommodation providers, family hosts, guides, activity operators, transport and other tourism businesses. Verification and approval are required before public promotion.</p></div><a className="site-pages-primary" href="/partner/onboarding/">Partner with XGetawaySX <ArrowRight size={16}/></a></section></>;
}

function TripsPage() {
  return <><section className="site-pages-intro"><p className="site-pages-eyebrow">12 WAYS TO GET AWAY</p><h2>Find the escape that fits your moment.</h2><p>These are experience categories, not currently available departures. Confirmed trips, dates, inclusions, prices and booking terms will be published when verified.</p></section><section className="site-pages-trip-grid">{tripTypes.map(({number,title,text,image,alt,position})=><article key={number} aria-label={alt} style={{ backgroundImage: `linear-gradient(180deg,rgba(7,25,43,.12) 0%,rgba(7,25,43,.78) 48%,rgba(7,25,43,.94) 100%),url("${image}")`, backgroundPosition: `center, ${position}` }}><span>{number}</span><h3>{title}</h3><p>{text}</p><a href="/account/">Plan around this <ArrowRight size={15}/></a></article>)}</section><section className="site-pages-note"><ShieldCheck size={22}/><div><h2>Clear details before you book.</h2><p>When an organised trip or provider offer is published, its dates, inclusions, price, availability, cancellation terms and payment schedule should be shown before acceptance. No live departure is being advertised on this page.</p></div></section></>;
}

function ContactPage() {
  return <><section className="site-pages-contact-grid"><article><div><Compass size={23}/></div><p className="site-pages-eyebrow">TRAVELLER ENQUIRIES</p><h2>Planning a getaway?</h2><p>Start with an account to keep your trip ideas and enquiries together as the platform develops.</p><a className="site-pages-primary" href="/account/">Go to customer account <ArrowRight size={16}/></a></article><article><div><HeartHandshake size={23}/></div><p className="site-pages-eyebrow">PARTNER ENQUIRIES</p><h2>Work with us.</h2><p>Tourism businesses and family hosts can begin through the partner onboarding pathway. Submissions are subject to verification and review.</p><a className="site-pages-primary" href="/partner/onboarding/">Partner onboarding <ArrowRight size={16}/></a></article><article><div><Mail size={23}/></div><p className="site-pages-eyebrow">GENERAL ENQUIRIES</p><h2>Have a question?</h2><p>For general questions, use the customer account pathway or partner onboarding route so your enquiry reaches the appropriate workflow.</p><a className="site-pages-text-link" href="/">Return to the home page <ArrowRight size={15}/></a></article></section><p className="site-pages-contact-footnote">A dedicated contact inbox and live concierge channel will be added after the relevant service details have been confirmed.</p></>;
}

export default function SitePages() {
  const current = page();
  useEffect(() => {
    const metadata = {
      about: { title: "About XGetawaySX | Travel Through Us", description: "Discover the story and philosophy behind XGetawaySX: connection, art and culture, discovery, learning and thoughtful travel technology." },
      services: { title: "Travel Services | XGetawaySX", description: "Explore how XGetawaySX is being built to help travellers discover places, plan personal getaways and connect with trusted tourism providers." },
      trips: { title: "Getaway Experiences | XGetawaySX", description: "Explore XGetawaySX getaway categories, from culture and adventure to family escapes, wellness, road trips and solo discovery." },
      contact: { title: "Contact XGetawaySX | Travel Through Us", description: "Connect with XGetawaySX about traveller enquiries, getaway planning and tourism partnership opportunities." },
    }[current];
    document.title = metadata.title;
    let description = document.querySelector('meta[name="description"]');
    if (!description) {
      description = document.createElement("meta");
      description.setAttribute("name", "description");
      document.head.appendChild(description);
    }
    description.setAttribute("content", metadata.description);
    const setMeta = (property: string, content: string) => {
      let tag = document.querySelector(`meta[property="${property}"]`);
      if (!tag) {
        tag = document.createElement("meta");
        tag.setAttribute("property", property);
        document.head.appendChild(tag);
      }
      tag.setAttribute("content", content);
    };
    setMeta("og:title", metadata.title);
    setMeta("og:description", metadata.description);
  }, [current]);
  return <Shell current={current}><PageHero current={current}/><div className="site-pages-content">{current === "about" ? <AboutPage/> : current === "services" ? <ServicesPage/> : current === "trips" ? <TripsPage/> : <ContactPage/>}</div></Shell>;
}
