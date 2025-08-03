import { createClient } from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/dist/umd/supabase.min.js';

const supabaseUrl = 'YOUR_SUPABASE_URL'; // Replace with actual URL
const supabaseKey = 'YOUR_SUPABASE_ANON_KEY'; // Replace with actual anon key
const supabase = createClient(supabaseUrl, supabaseKey);

// Example: Fetch public data if needed
async function getPublicEvents() {
    try {
        const { data, error } = await supabase.from('events').select('*');
        if (error) throw error;
        return data;
    } catch (error) {
        console.error('Error fetching events:', error);
        return [];
    }
}