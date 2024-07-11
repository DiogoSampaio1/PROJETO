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
    <v-btn color="primary" @click="openAddDialog">Adicionar Pessoa</v-btn>
    <v-data-table
      :headers="headers"
      :items="filteredItems"
      class="elevation-1"
      item-value="id"
      item-key="id"
      :search="search"
    >
      <template v-slot:item.action="{ item }">
        <v-icon small @click="editItem(item)">
          mdi-pencil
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
            <v-text-field v-model="editedItem.name" label="Nome" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.cellphone_number" label="Número do Telemóvel" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.email" label="Email" :rules="rules" required></v-text-field>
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
          <span class="headline">Adicionar Pessoa</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation>
            <v-text-field v-model="newItem.ist_number" label="Número IST" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.name" label="Nome" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.cellphone_number" label="Número do Telemóvel" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.email" label="Email" :rules="rules" required></v-text-field>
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

interface Person {
  id?: number; // Make ID optional for new entries
  ist_number: string;
  name: string;
  cellphone_number: string;
  email: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'Número IST', value: 'ist_number',title: 'Número IST', sortable: true},
      { text: 'Nome', value: 'name', title: 'Nome'},
      { text: 'Número do Telemóvel', value: 'cellphone_number',title: 'Número do Telemóvel'},
      { text: 'Email', value: 'email', title: 'Email'},
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Person[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Person | null>(null);
    const newItem = ref<Person>({
      ist_number: '',
      name: '',
      cellphone_number: '',
      email: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Obrigatório',
    ];

    const formTitle = ref('');

    const closeEditDialog = () => {
      dialog.value = false;
    };

    const closeAddDialog = () => {
      addDialog.value = false;
    };

    const saveEdit = () => {
      if (valid.value && editedItem.value) {
        axios.put('http://127.0.0.1:5000/people', editedItem.value)
          .then(response => {
            const index = items.value.findIndex((item) => item.ist_number === editedItem.value?.ist_number);
            if (index !== -1) {
              items.value.splice(index, 1, editedItem.value);
            }
            closeEditDialog();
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
        axios.post('http://127.0.0.1:5000/people', newItem.value)
          .then(response => {
            items.value.push({ ...newItem.value, id: Date.now() });
            closeAddDialog();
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

    const openAddDialog = () => {
      newItem.value = {
        ist_number: '',
        name: '',
        cellphone_number: '',
        email: ''
      };
      addDialog.value = true;
    };

    const editItem = (item: Person) => {
      editedItem.value = { ...item };
      formTitle.value = 'Editar Pessoa';
      dialog.value = true;
    };


    const filteredItems = computed(() => {
      if (!search.value) {
        return items.value;
      }
      return items.value.filter((item) => {
        return Object.values(item).some((value) =>
          String(value).toLowerCase().includes(search.value.toLowerCase())
        );
      });
    });

    onMounted(() => {
      axios.get<Person[]>('http://127.0.0.1:5000/people')
        .then(response => {
          items.value = response.data.map((item, index) => ({ ...item, id: index + 1 })); // Add unique ID to each item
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