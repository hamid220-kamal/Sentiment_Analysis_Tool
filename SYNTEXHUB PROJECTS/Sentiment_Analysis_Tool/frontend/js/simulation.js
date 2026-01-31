export class WarRoomSimulation {
    constructor(onNewMessage) {
        this.onNewMessage = onNewMessage;
        this.isRunning = false;
        this.timer = null;

        this.dummyData = [
            "This product changed my life, absolutely incredible!",
            "Worst service ever, never buying again.",
            "I'm surprised by how fast the shipping was.",
            "The quality is mediocre at best, sadly.",
            "Wow, I didn't expect this to work so well!",
            "I am furious with the customer support.",
            "Decent experience, but room for improvement.",
            "Highly recommended for everyone!",
            "Complete waste of money, do not buy.",
            "I'm so happy with my purchase :)"
        ];
    }

    start() {
        if (this.isRunning) return;
        this.isRunning = true;
        this.simulate();
    }

    stop() {
        this.isRunning = false;
        if (this.timer) clearTimeout(this.timer);
    }

    simulate() {
        if (!this.isRunning) return;

        const randomText = this.dummyData[Math.floor(Math.random() * this.dummyData.length)];
        this.onNewMessage(randomText);

        // Random interval between 1s and 3s
        const interval = 1000 + Math.random() * 2000;
        this.timer = setTimeout(() => this.simulate(), interval);
    }
}
