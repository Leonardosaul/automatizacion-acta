from pathlib import Path
from shutil import copyfile
from dataclasses import dataclass

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement

from copy import deepcopy

from app.core.progress import progress

from app.schema.document_schema import DocumentData

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE = (
    BASE_DIR /
    "template" /
    "document" /
    "acta_template.docx"
)

OUTPUT = (
    BASE_DIR /
    "output" /
    "documents"
)

OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)

def generate_documents(
    documents: list[DocumentData],
) -> list[str]:

    total = len(documents)

    generated_files: list[str] = []

    for index, document_data in enumerate(documents, start=1):

        percent = 5 + int((index / total) * 45)

        progress.publish(
            percent=percent,
            message=f"[{index}/{total}] Generando acta de {document_data.customer}..."
        )

        service = WordService(document_data)

        generated_files.append(
            service.generate()
        )

    return generated_files

@dataclass
class EquipmentBlock:

    paragraph: Paragraph

    table: Table

class WordService:

    def __init__(
        self,
        document_data: DocumentData
    ):

        self.data = document_data

        self.filename = self._build_filename()

        self.output_file = OUTPUT / self.filename

        copyfile(
            TEMPLATE,
            self.output_file
        )

        self.document = Document(
            self.output_file
        )

    def generate(self) -> str:

        self.replace_placeholders()

        self.fill_summary_table()

        self.fill_detail_tables()

        self.save()

        return str(
            self.output_file
        )

    def save(self):

        self.document.save(
            self.output_file
        )

    ####################################################
    # PLACEHOLDERS
    ####################################################

    def replace_placeholders(self):

        values = {

            "{{CLIENTE}}":
                self.data.customer,

            "{{EVENTO}}":
                self.data.event,

            "{{DNI}}":
                "",

            "{{FECHA}}":
                "",

            "{{TIEMPO}}":
                "",

            "{{FIRMA_CLIENTE}}":
                self.data.customer,

            "{{FIRMA_SOPORTE}}":
                ""

        }

        self._replace_document(
            values
        )

    ####################################################
    # PRIVATE
    ####################################################

    def _replace_document(
        self,
        values: dict
    ):

        for paragraph in self.document.paragraphs:

            self._replace_text(
                paragraph,
                values
            )

        for table in self.document.tables:

            self._replace_table(
                table,
                values
            )

    def _replace_table(
        self,
        table: Table,
        values: dict
    ):

        for row in table.rows:

            for cell in row.cells:

                for paragraph in cell.paragraphs:

                    self._replace_text(
                        paragraph,
                        values
                    )

    def _replace_text(
        self,
        paragraph: Paragraph,
        values: dict
    ):

        for key, value in values.items():

            if key in paragraph.text:

                paragraph.text = paragraph.text.replace(
                    key,
                    value
                )

    ####################################################
    # UTILS
    ####################################################

    def _build_filename(self) -> str:

        customer = self._sanitize(
            self.data.customer
        )

        event = self._sanitize(
            self.data.event
        )

        return (
            f"Acta_{customer}_{event}.docx"
        )

    def _sanitize(
        self,
        text: str
    ) -> str:

        invalid = "\\/:*?<>|"

        for char in invalid:

            text = text.replace(
                char,
                ""
            )

        return text.strip()
    
    def _table(
        self,
        index: int
    ) -> Table:
        return self.document.tables[index]
    
    def debug_tables(self):

        for index, table in enumerate(self.document.tables):

            for row in table.rows:

                values = []

                for cell in row.cells:

                    values.append(cell.text)
    
    def fill_summary_table(self):

        table = self._table(1)

        # eliminar la fila plantilla
        table._tbl.remove(
            table.rows[1]._tr
        )

        for index, equipment in enumerate(
            self.data.equipments,
            start=1
        ):

            row = table.add_row()

            row.cells[0].text = str(index)

            row.cells[1].text = equipment.equipment

            row.cells[2].text = str(
                equipment.quantity
            )
    
    def _body(self):
        return self.document._body._element
    
    def _paragraphs(self):
        return self.document.paragraphs
    
    def _tables(self):
        return self.document.tables
    
    def _paragraph(
        self,
        index: int
    ) -> Paragraph:
        return self.document.paragraphs[index]
    
    def _table(
        self,
        index: int
    ) -> Table:
        return self.document.tables[index]

    def _find_placeholder(
        self,
        placeholder: str
    ) -> Paragraph | None:

        for index, paragraph in enumerate(self.document.paragraphs):
            if placeholder in paragraph.text:
                return paragraph

        return None
    
    def _find_table_placeholder(
        self,
        placeholder: str
    ) -> Table | None:

        for table in self.document.tables:

            for row in table.rows:

                for cell in row.cells:

                    if placeholder in cell.text:

                        return table

        return None
    
    def _duplicate_paragraph(
        self,
        paragraph: Paragraph
    ) -> Paragraph:

        paragraph_xml = deepcopy(
            paragraph._element
        )

        paragraph._element.addnext(
            paragraph_xml
        )

        return Paragraph(
            paragraph_xml,
            paragraph._parent
        )
    
    def _duplicate_table(
        self,
        table: Table
    ) -> Table:

        table_xml = deepcopy(
            table._tbl
        )

        table._tbl.addnext(
            table_xml
        )

        return Table(
            table_xml,
            table._parent
        )
    
    def _remove_table(
        self,
        table: Table
    ):

        table._tbl.getparent().remove(
            table._tbl
        )

    def _remove_paragraph(
        self,
        paragraph: Paragraph
    ):

        paragraph._element.getparent().remove(
            paragraph._element
        )

    def _clear_table(
        self,
        table: Table
    ):

        while len(table.rows) > 1:

            table._tbl.remove(
                table.rows[1]._tr
            )

    def _copy_row(
        self,
        table: Table
    ):

        template_row = table.rows[-1]

        new_row = deepcopy(
            template_row._tr
        )

        table._tbl.append(
            new_row
        )

        return table.rows[-1]
    
    def _find_equipment_block(
        self
    ) -> EquipmentBlock:

        paragraph = self._find_placeholder(
            "{{NOMBRE_EQUIPO}}"
        )

        table = self._find_table_placeholder(
            "{{CODIGO}}"
        )

        return EquipmentBlock(
            paragraph=paragraph,
            table=table
        )
    
    def _duplicate_block(
        self,
        block: EquipmentBlock
    ) -> EquipmentBlock:

        new_paragraph = self._duplicate_paragraph(
            block.paragraph
        )

        new_table = self._duplicate_table(
            block.table
        )

        return EquipmentBlock(
            paragraph=new_paragraph,
            table=new_table
        )
    
    def _fill_block(
        self,
        block: EquipmentBlock,
        equipment
    ):

        self._replace_text(
            block.paragraph,
            {
                "{{NOMBRE_EQUIPO}}":
                    equipment.equipment
            }
        )

        self._fill_codes(
            block.table,
            equipment.codes
        )

    def _fill_codes(
        self,
        table: Table,
        codes: list[str]
    ):

        self._clear_table(table)

        for index, code in enumerate(codes, start=1):

            row = self._copy_row(table)

            row.cells[0].text = str(index)

            row.cells[1].text = code

            row.cells[2].text = ""

    def _replace_paragraph(
        self,
        paragraph: Paragraph,
        value: str
    ):

        self._replace_text(
            paragraph,
            {
                "{{NOMBRE_EQUIPO}}": value
            }
        )

    def fill_detail_tables(self):

        template_paragraph = self._find_placeholder(
            "{{NOMBRE_EQUIPO}}"
        )

        template_table = self._find_table_placeholder(
            "{{CODIGO}}"
        )

        first = True

        for index, equipment in enumerate(self.data.equipments, start=1):

            if first:
                paragraph = template_paragraph
                table = template_table
                first = False

            else:
                paragraph = self._duplicate_paragraph_after(
                    template_table,
                    template_paragraph
                )

                table = self._duplicate_table_after(
                    paragraph,
                    template_table
                )

            paragraph.text = f"{index}) {equipment.equipment.capitalize()}"

            self._fill_codes(
                table,
                equipment.codes
            )

    def _duplicate_paragraph_after(
        self,
        after_table,
        template_paragraph
    ) -> Paragraph:

        new_xml = deepcopy(template_paragraph._p)

        after_table._tbl.addnext(new_xml)

        return Paragraph(
            new_xml,
            template_paragraph._parent
        )
    
    def _duplicate_table_after(
        self,
        after_paragraph,
        template_table
    ):

        new_xml = deepcopy(template_table._tbl)

        after_paragraph._p.addnext(new_xml)

        return Table(
            new_xml,
            template_table._parent
        )