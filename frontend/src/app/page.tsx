export default function Home() {
  return (
    <div className="flex flex-col flex-1 items-center justify-center bg-background">
      <main className="flex flex-1 w-full flex-col py-2.5 px-4 sm:px-8 lg:px-16 sm:items-start">
        <h1 className="text-foreground font-extrabold tracking-tighter text-4xl py-2.5">
          <span className="text-primary">Bid</span>Live
        </h1>
        <section className="flex flex-col flex-1 justify-center items-center w-full text-center">
          <h2 className="text-6xl sm:text-7xl lg:text-8xl py-2.5 text-primary leading-none font-black tracking-tighter">
            <span className="text-foreground block">Find it.</span> Bid on it.
          </h2>

          <p className="text-base max-w-xs text-balance sm:text-lg lg:text-xl text-muted-foreground font-medium py-2.5">
            Live auctions for textbooks, tech and more on campus.
          </p>

          <p className="text-base tracking-widest uppercase">
            Coming Soon
            <span className="text-primary text-6xl leading-none">.</span>
          </p>
        </section>
      </main>
    </div>
  );
}
