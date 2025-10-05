// Main application JavaScript file
import { formatData } from './utils/helpers.js';
import { User } from './models/user.js';

class Application {
    constructor() {
        this.users = [];
        this.initialized = false;
    }

    async initialize() {
        console.log('Initializing application...');
        this.initialized = true;
    }

    addUser(name) {
        const user = new User(name);
        this.users.push(user);
        return user;
    }

    processData(data) {
        return formatData(data);
    }
}

export default Application;
