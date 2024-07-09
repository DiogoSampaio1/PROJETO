<template>
    <v-container>
      <v-text-field
        v-model="search"
        label="Pesquisar..."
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
        { text: 'Número IST', value: 'ist_number', title: 'Número IST' },
        { text: 'Nome', value: 'name', title: 'Nome' },
        { text: 'Nome do Grupo', value: 'group_name', title: 'Nome do Grupo' },
        { text: 'Nome da Sala', value: 'room_name', title: 'Nome da Sala' },
        { text: 'Data de Revogação', value: 'revoked_at', title: 'Data de Revogação' },
        { text: 'Data de modificação', value: 'modified_at', title: 'Data de modificação' },
        { text: 'Observações', value: 'observations', title: 'Observações' },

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
  