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
    <v-btn color="primary" @click="openAddDialog">Adicionar Sala</v-btn>
    <v-data-table
      :headers="headers"
      :items="filteredItems"
      class="elevation-1"
      item-value="room_id"
      item-key="room_id"
      :search="search"
    >
      <template v-slot:item.action="{ item }">
        <v-icon small @click="editItem(item)">
          mdi-pencil
        </v-icon>
        <v-icon small @click="deleteItem(item)">
          mdi-delete
        </v-icon>
      </template>
    </v-data-table>

    <!-- Edit Dialog -->
    <v-dialog v-model="dialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">{{ formTitle }}</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="form" v-model="valid" lazy-validation>
            <v-text-field v-model="editedItem.room_name" label="Nome Atual da Sala" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.new_room_name" label="Novo Nome da Sala"></v-text-field>
            <v-text-field v-model="editedItem.floor" label="Floor" :rules="rules"></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeEditDialog">Cancelar</v-btn>
          <v-btn color="blue darken-1" text @click="saveEdit">Confirmar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Add Dialog -->
    <v-dialog v-model="addDialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">Adicionar Sala</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation>
            <v-text-field v-model="newItem.room_name" label="Nome da Sala" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.floor" label="Andar" :rules="rules" required></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeAddDialog">Cancelar</v-btn>
          <v-btn color="blue darken-1" text @click="saveAdd">Confirmar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, computed } from 'vue';
import axios from 'axios';

interface Room {
  room_id?: number; // Make room_id optional for new entries
  room_name: string;
  new_room_name?: string;
  floor: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'Sala ID', value: 'room_id', title: 'Sala ID' },
      { text: 'Nome da Sala', value: 'room_name', title: 'Nome da Sala' },
      { text: 'Andar', value: 'floor', title: 'Andar' },
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Room[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Room | null>(null);
    const newItem = ref<Room>({
      room_name: '',
      floor: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Obrigatório',
    ];

    const formTitle = ref('');

    const fetchRooms = () => {
      axios.get<Room[]>('http://127.0.0.1:5000/rooms')
        .then(response => {
          items.value = response.data;
        })
        .catch(err => {
          console.error('Axios error:', err);
          if (err.response) {
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
        });
    };

    const closeEditDialog = () => {
      dialog.value = false;
    };

    const closeAddDialog = () => {
      addDialog.value = false;
    };

    const saveEdit = () => {
      if (valid.value && editedItem.value) {
        const payload = {
          room_name: editedItem.value.room_name,
          new_room_name: editedItem.value.new_room_name || editedItem.value.room_name,
          floor: editedItem.value.floor
        };

        axios.put('http://127.0.0.1:5000/rooms', payload)
          .then(response => {
            closeEditDialog();
            fetchRooms(); // Refresh the table data
          })
          .catch(err => {
            console.error('Axios error:', err);
            if (err.response) {
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
          });
      }
    };

    const saveAdd = () => {
      if (addValid.value && newItem.value) {
        axios.post('http://127.0.0.1:5000/rooms', newItem.value)
          .then(response => {
            closeAddDialog();
            fetchRooms(); // Refresh the table data
          })
          .catch(err => {
            console.error('Axios error:', err);
            if (err.response) {
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.')
            }
          });
      }
    };

    const openAddDialog = () => {
      newItem.value = {
        room_name: '',
        floor: ''
      };
      addDialog.value = true;
    };

    const editItem = (item: Room) => {
      editedItem.value = { ...item, new_room_name: item.room_name };
      formTitle.value = 'Editar Sala';
      dialog.value = true;
    };

    const deleteItem = (item: Room) => {
      axios.delete('http://127.0.0.1:5000/rooms', {
        params: {
          room_name: item.room_name
        }
      })
      .then(response => {
        fetchRooms(); // Refresh the table data
      })
      .catch(err => {
        console.error('Axios error:', err);
        if (err.response) { 
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
      });
    };

    const filteredItems = computed(() => {
      if (!search.value) {
        return items.value;
      }
      return items.value.filter(item => {
        return Object.values(item).some(value =>
          String(value).toLowerCase().includes(search.value.toLowerCase())
        );
      });
    });

    onMounted(() => {
      fetchRooms(); // Fetch rooms when the component is mounted
    });

    return {
      headers,
      items,
      search,
      dialog,
      addDialog,
      editedItem,
      newItem,
      valid,
      addValid,
      rules,
      formTitle,
      closeEditDialog,
      closeAddDialog,
      saveEdit,
      saveAdd,
      openAddDialog,
      editItem,
      deleteItem,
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