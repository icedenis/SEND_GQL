const fs = require('fs');

const propertiesToRemove = ['refresh_token', 'device_id'];

function findProblematicProperties(obj, path = '') {
    if (typeof obj !== 'object' || obj === null) return;
    Object.entries(obj).forEach(([key, value]) => {
        const currentPath = path ? `${path}.${key}` : key;
        if (propertiesToRemove.includes(key)) {
            console.log(`Found ${key} at: ${currentPath}`);
        }
        if (typeof value === 'object' && value !== null) {
            findProblematicProperties(value, currentPath);
        }
    });
}

function cleanSchema(obj) {
    if (typeof obj !== 'object' || obj === null) return obj;
    if (Array.isArray(obj)) {
        return obj.map(item => cleanSchema(item));
    }
    const cleanedObj = {};
    Object.entries(obj).forEach(([key, value]) => {
        if (propertiesToRemove.includes(key)) {
            console.log(`Removing ${key} property`);
            return;
        }
        if (typeof value === 'object' && value !== null) {
            cleanedObj[key] = cleanSchema(value);
        } else {
            cleanedObj[key] = value;
        }
    });
    return cleanedObj;
}

const schema = JSON.parse(fs.readFileSync('./django_schema.json', 'utf8'));
console.log('Finding problematic properties in original schema:');
findProblematicProperties(schema);

const cleanedSchema = cleanSchema(schema);

console.log('\nChecking for remaining problematic properties:');
findProblematicProperties(cleanedSchema);

fs.writeFileSync('./cleaned_schema.json', JSON.stringify(cleanedSchema, null, 2));
console.log('\nSchema cleaned successfully');
