<template>
    <v-container>
      <v-text-field
        v-model="search"
        label="Search"
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        hide-details
        single-line
      ></v-text-field>
      <v-data-table
        :headers="headers"
        :items="filteredItems"
        class="elevation-1"
        item-key="access_id"
        :search="search"
      >
      </v-data-table>
    </v-container>
  </template>
  
  <script lang="ts">
  import { defineComponent, ref, onMounted, computed } from 'vue';
  import axios from 'axios';
  
  interface Geral {
    access_type: string;
    access_id: number;
    created_at: string;
    ist_number: string;
    name: string;
    room_id: number;
    room_name: string;
    revoked_at: string | null;
    modified_at: string;
    observations: string;
    group_name: string;
  }
  
  export default defineComponent({
    setup() {
        const headers = ref([
        { text: 'ist_number', value: 'ist_number', title: 'IST Number' },
        { text: 'Name', value: 'name', title: 'Name' },
        { text: 'Group Name', value: 'group_name', title: 'Group Name' },
        { text: 'Room Name', value: 'room_name', title: 'Room Name' },
        { text: 'Revoked At', value: 'revoked_at', title: 'Revoked At' },
        { text: 'Modified At', value: 'modified_at', title: 'Modified At' },
        { text: 'Observations', value: 'observations', title: 'Observations' },

      ]);
  
      const items = ref<Geral[]>([]);
      const search = ref('');
  
      const filteredItems = computed(() => {
        if (!search.value) {
          return items.value;
        }
        const searchQuery = search.value.toLowerCase();
        return items.value.filter(item => {
          return (
            item.ist_number.toLowerCase().includes(searchQuery) ||
            item.name.toLowerCase().includes(searchQuery) ||
            item.room_name.toLowerCase().includes(searchQuery) ||
            item.group_name.toLowerCase().includes(searchQuery) ||
            item.observations.toLowerCase().includes(searchQuery)
          );
        });
      });
  
      onMounted(() => {
        axios.get<Geral[]>('http://127.0.0.1:5000/geral')
          .then(response => {
            items.value = response.data;
          })
          .catch(err => {
            console.error('Axios error:', err);
          });
      });
  
      return {
        headers,
        items,
        search,
        filteredItems
      };
    }
  });
  </script>
  
  <style scoped>
  .error {
    color: red;
    margin-top: 20px;
  }
  </style>
  